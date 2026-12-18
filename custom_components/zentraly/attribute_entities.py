"""Project addressed Zentraly capabilities onto Home Assistant entities."""

from collections.abc import Callable
from datetime import datetime
import logging
from typing import Any, cast, override

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    PRESET_NONE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.components.cover import (
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.components.light import ATTR_BRIGHTNESS, ColorMode, LightEntity
from homeassistant.components.number import NumberDeviceClass, NumberEntity
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.components.switch import SwitchEntity
from homeassistant.components.valve import (
    ValveDeviceClass,
    ValveEntity,
    ValveEntityFeature,
)
from homeassistant.const import ATTR_TEMPERATURE, EntityCategory, UnitOfTemperature
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from zentraly import (
    Attribute,
    DeviceModel,
    ZentralyApiError,
    ZentralyAttributeApi,
    ZentralyValidationError,
)

from .actions import translate_action_errors
from .coordinator import ZentralyUpdateCoordinator
from .models import ZentralyConfigEntry, ZentralyDevice
from .temperature import snap_converted_temperature

_LOGGER = logging.getLogger(__name__)
_POWER_TRANSLATION_KEYS = {
    DeviceModel.ZTPRD: "pump_power",
    DeviceModel.ZTWKC: "dry_contact",
}


class AttributeEntity(CoordinatorEntity[ZentralyUpdateCoordinator]):
    """Share identity, availability and profile visibility across attribute entities."""

    _attr_has_entity_name = True

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        if device.coordinator is None:
            raise ValueError("Set up the device coordinator before adding entities")
        super().__init__(device.coordinator)
        self._device = device
        self._api = api
        self._field = field
        self._attr_device_info = device.device_info
        self._attr_unique_id = f"{device.device_id}_{field.key.replace('.', '_')}"
        self._attr_translation_key = field.capability + (
            "_channel" if field.channel else ""
        )
        if field.channel is not None:
            self._attr_translation_placeholders = {"channel": str(field.channel)}
        if field.category is not None:
            self._attr_entity_category = EntityCategory(field.category)

    @property
    def _value(self) -> Any:
        key = self._field.key
        if key == "sensor.operating_mode":
            key = self._api.commands.profile_key or key
        return self._api.values.get(key)

    @property
    def _profile_enabled(self) -> bool:
        return self._api.enabled(self._field)

    @property
    @override
    def available(self) -> bool:
        return super().available and self._device.available and self._profile_enabled

    @override
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._sync_profile_visibility()

    @callback
    @override
    def _handle_coordinator_update(self) -> None:
        self._sync_profile_visibility()
        super()._handle_coordinator_update()

    @callback
    def _sync_profile_visibility(self) -> None:
        if self._api.commands.profile_key is None or self._field.requires is None:
            return
        registry = er.async_get(self.hass)
        if (entry := registry.async_get(self.entity_id)) is None:
            return
        if (
            self._profile_enabled
            and entry.hidden_by is er.RegistryEntryHider.INTEGRATION
        ):
            registry.async_update_entity(self.entity_id, hidden_by=None)
        elif not self._profile_enabled and entry.hidden_by is None:
            registry.async_update_entity(
                self.entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION
            )

    @translate_action_errors
    async def _write(self, value: bool | float | str, key: str | None = None) -> None:
        if not self.available:
            raise ZentralyValidationError("Entity is not available in the current mode")
        await self.coordinator.async_wait_for_refresh()
        await self._api.write(key or self._field.key, value)


class AttributeBinarySensor(AttributeEntity, BinarySensorEntity):
    """A binary value reported by a device."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        if field.device_class:
            self._attr_device_class = BinarySensorDeviceClass(field.device_class)

    @property
    @override
    def is_on(self) -> bool | None:
        return cast(bool | None, self._value)


class AttributeSensor(AttributeEntity, SensorEntity):
    """A measurement or read-only state reported by a device."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        if field.device_class:
            self._attr_device_class = SensorDeviceClass(field.device_class)
        self._attr_native_unit_of_measurement = field.unit
        if field.options:
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = [value for _, value in field.options]
        elif field.capability in {
            "daily_water_usage",
            "monthly_water_usage",
            "daily_energy",
            "life_time",
            "output_time",
        }:
            self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        elif field.unit is not None:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    @override
    def native_value(self) -> str | float | int | None:
        return cast(str | float | int | None, self._value)


class AttributeSwitch(AttributeEntity, SwitchEntity):
    """A boolean attribute or on/off command."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Name a dedicated output by its function."""
        super().__init__(device, api, field)
        if field.key == "switch.power" and (
            key := _POWER_TRANSLATION_KEYS.get(device.device_model)
        ):
            self._attr_translation_key = key

    @property
    @override
    def is_on(self) -> bool | None:
        return cast(bool | None, self._value)

    @override
    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._write(True)

    @override
    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._write(False)


class AttributeSelect(AttributeEntity, SelectEntity):
    """A selection from options declared by the model."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        self._attr_options = [
            value for _, value in field.options if value not in field.read_only_options
        ]

    @property
    @override
    def current_option(self) -> str | None:
        return cast(str | None, self._value)

    @override
    async def async_select_option(self, option: str) -> None:
        await self._write(option)


class AttributeButton(AttributeEntity, ButtonEntity):
    """A momentary command."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Mark device restart commands with Home Assistant's restart class."""
        super().__init__(device, api, field)
        if field.capability == "reset_device":
            self._attr_device_class = ButtonDeviceClass.RESTART

    @override
    async def async_press(self) -> None:
        await self._write(1)


class AttributeNumber(AttributeEntity, NumberEntity):
    """A number configuration or timer."""

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        if field.bounds is None:
            raise ValueError("Number attributes must declare their range")
        (
            self._attr_native_min_value,
            self._attr_native_max_value,
            self._attr_native_step,
        ) = field.bounds
        self._attr_native_unit_of_measurement = field.unit
        if field.device_class:
            self._attr_device_class = NumberDeviceClass(field.device_class)
        self._pending: float | None = None
        self._cancel_pending: Callable[[], None] | None = None

    @override
    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self._cancel_timer)

    @property
    @override
    def native_value(self) -> float | None:
        return (
            self._pending
            if self._pending is not None
            else cast(float | None, self._value)
        )

    @override
    async def async_set_native_value(self, value: float) -> None:
        if self._field.capability != "timer":
            await self._write(snap_converted_temperature(self, value))
            return
        self._cancel_timer()
        self._pending = value
        self._cancel_pending = async_call_later(self.hass, 3, self._commit_timer)
        self.async_write_ha_state()

    @callback
    def _cancel_timer(self) -> None:
        if self._cancel_pending is not None:
            self._cancel_pending()
            self._cancel_pending = None
        self._pending = None

    async def _commit_timer(self, now: datetime) -> None:
        value = self._pending
        self._cancel_pending = None
        if value is None:
            return
        try:
            await self._write(value)
        except ZentralyApiError, HomeAssistantError:
            _LOGGER.debug("Timer write failed for %s", self.entity_id)
        finally:
            if self._cancel_pending is None:
                self._pending = None
                if self.hass.states.get(self.entity_id) is not None:
                    self.async_write_ha_state()


class AttributeLight(AttributeEntity, LightEntity):
    """A dimmer with independent power and brightness."""

    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_translation_key = None

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        self._attr_name = None
        self._attr_translation_key = None

    @property
    @override
    def is_on(self) -> bool | None:
        return cast(bool | None, self._value)

    @property
    @override
    def brightness(self) -> int | None:
        value = self._api.values.get("light.brightness")
        return round(float(value) * 255 / 100) if value is not None else None

    @override
    async def async_turn_on(self, **kwargs: Any) -> None:
        if (brightness := kwargs.get(ATTR_BRIGHTNESS)) is not None:
            await self._write(round(brightness * 100 / 255), "light.brightness")
        else:
            await self._write(True)

    @override
    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._write(False)


class AttributeCover(AttributeEntity, CoverEntity):
    """A curtain with movement and position reports."""

    _attr_device_class = CoverDeviceClass.CURTAIN
    _attr_supported_features = (
        CoverEntityFeature.OPEN
        | CoverEntityFeature.STOP
        | CoverEntityFeature.CLOSE
        | CoverEntityFeature.SET_POSITION
    )

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        self._attr_name = None
        self._attr_translation_key = None

    @property
    @override
    def is_opening(self) -> bool | None:
        return None if self._value is None else self._value == "opening"

    @property
    @override
    def is_closing(self) -> bool | None:
        return None if self._value is None else self._value == "closing"

    @property
    @override
    def is_closed(self) -> bool | None:
        position = self.current_cover_position
        return None if position is None else position == 0

    @property
    @override
    def current_cover_position(self) -> int | None:
        return cast(int | None, self._api.values.get("cover.position"))

    @override
    async def async_open_cover(self, **kwargs: Any) -> None:
        await self._write("opening")

    @override
    async def async_close_cover(self, **kwargs: Any) -> None:
        await self._write("closing")

    @override
    async def async_stop_cover(self, **kwargs: Any) -> None:
        await self._write("stopped")

    @override
    async def async_set_cover_position(self, **kwargs: Any) -> None:
        await self._write(kwargs["position"], "cover.position")


class AttributeValve(AttributeEntity, ValveEntity):
    """A valve whose supported actions are declared by the model."""

    _attr_reports_position = False

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        if field.writable:
            self._attr_device_class = ValveDeviceClass.WATER
            self._attr_supported_features = (
                ValveEntityFeature.OPEN | ValveEntityFeature.CLOSE
            )

    @property
    @override
    def is_closed(self) -> bool | None:
        return None if self._value is None else not self._value

    @override
    async def async_open_valve(self, **kwargs: Any) -> None:
        await self._write(True)

    @override
    async def async_close_valve(self, **kwargs: Any) -> None:
        await self._write(False)


_HVAC = {HVACMode.OFF: "off", HVACMode.AUTO: "auto", HVACMode.HEAT: "manual"}
_PRESETS = ("away", "comfort", "antifreeze", "on")


class AttributeClimate(AttributeEntity, ClimateEntity):
    """A thermostat with model-declared presets and supervised mode."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = list(_HVAC)
    _attr_preset_modes = [PRESET_NONE, *_PRESETS]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(
        self, device: ZentralyDevice, api: ZentralyAttributeApi, field: Attribute
    ) -> None:
        """Initialize the entity with the fields this model declares."""
        super().__init__(device, api, field)
        self._attr_name = None
        self._attr_translation_key = "thermostat"
        self._attr_unique_id = device.device_id
        bounds = api.fields["climate.target_temperature"].bounds
        if bounds is None:
            raise ValueError("Thermostats must declare a target temperature range")
        self._attr_min_temp, self._attr_max_temp, self._attr_target_temperature_step = (
            bounds
        )
        (
            self._attr_native_min_temp,
            self._attr_native_max_temp,
            self._attr_native_target_temperature_step,
        ) = bounds
        self._temperature_step = bounds[2]

    @property
    @override
    def hvac_mode(self) -> HVACMode | None:
        mode = self._api.values.get("climate.operation_mode")
        if mode == "off":
            return HVACMode.OFF
        if mode == "auto":
            return HVACMode.AUTO
        return HVACMode.HEAT if mode in ("manual", *_PRESETS) else None

    @property
    @override
    def preset_mode(self) -> str:
        mode = self._api.values.get("climate.operation_mode")
        return str(mode) if mode in _PRESETS else PRESET_NONE

    @property
    @override
    def hvac_action(self) -> HVACAction | None:
        if not self._profile_enabled:
            return None
        if self.hvac_mode is HVACMode.OFF:
            return HVACAction.OFF
        demand = self._api.values.get("climate.heat_demand")
        if demand is None:
            return None
        return HVACAction.HEATING if demand else HVACAction.IDLE

    @property
    @override
    def native_current_temperature(self) -> float | None:
        if not self._profile_enabled:
            return None
        return cast(float | None, self._api.values.get("climate.local_temperature"))

    @property
    @override
    def native_target_temperature(self) -> float | None:
        if not self._profile_enabled:
            return None
        return cast(float | None, self._api.values.get("climate.target_temperature"))

    @override
    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        await self._write(_HVAC[hvac_mode], "climate.operation_mode")

    @override
    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self._write(
            "manual" if preset_mode == PRESET_NONE else preset_mode,
            "climate.operation_mode",
        )

    @override
    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (value := kwargs.get(ATTR_TEMPERATURE)) is not None:
            step = self._temperature_step
            await self._write(
                round(float(value) / step) * step, "climate.target_temperature"
            )
        if (mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self.async_set_hvac_mode(mode)


_FACTORIES: dict[str, type[AttributeEntity]] = {
    "binary_sensor": AttributeBinarySensor,
    "button": AttributeButton,
    "climate": AttributeClimate,
    "cover": AttributeCover,
    "light": AttributeLight,
    "number": AttributeNumber,
    "select": AttributeSelect,
    "sensor": AttributeSensor,
    "switch": AttributeSwitch,
    "valve": AttributeValve,
}


def add_attribute_entities(
    entry: ZentralyConfigEntry,
    platform: str,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add parent and child entities for a single platform."""
    for subentry, device in [
        (None, entry.runtime_data.device),
        *entry.runtime_data.children.items(),
    ]:
        if (api := device.attribute_api) is None:
            continue
        factory = _FACTORIES[platform]
        entities = []
        for field in api.fields.values():
            if field.platform != platform:
                continue
            if platform in {"climate", "cover", "light"} and field.capability != (
                "target_temperature" if platform == "climate" else "power"
            ):
                continue
            entities.append(factory(device, api, field))
        if platform == "sensor" and api.commands.profile_key is not None:
            mode = api.fields[api.commands.profile_key]
            entities.append(
                AttributeSensor(
                    device,
                    api,
                    Attribute(
                        "sensor.operating_mode",
                        mode.cluster,
                        mode.attribute_id,
                        options=mode.options,
                        requires=api.fields["climate.target_temperature"].requires,
                    ),
                )
            )
        if entities:
            async_add_entities(entities, config_subentry_id=subentry)
