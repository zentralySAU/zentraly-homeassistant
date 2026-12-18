"""Exercise the new device models through the real Home Assistant platforms."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta
from types import MappingProxyType
from typing import Any
from unittest.mock import MagicMock

from homeassistant.config_entries import ConfigEntryState, ConfigSubentry
from homeassistant.const import (
    ATTR_DEVICE_CLASS,
    ATTR_ENTITY_ID,
    ATTR_UNIT_OF_MEASUREMENT,
    CONF_DEVICE_ID,
    CONF_MAC,
    CONF_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_system import US_CUSTOMARY_SYSTEM
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.zentraly.config_flow import SUBENTRY_TYPE_DEVICE
from custom_components.zentraly.const import DOMAIN

MAC = "1122334455667788"


@dataclass
class Transport:
    """Represent the device-side attributes and capture protocol requests."""

    api: MagicMock
    values: dict[tuple[int, int, int], int | str] = field(default_factory=dict)
    requests: list[dict[str, Any]] = field(default_factory=list)

    async def execute(
        self, builder: Callable[[int], dict[str, Any]]
    ) -> tuple[int, dict[str, Any]]:
        """Accept commands and return configured wire values."""
        command = builder(1)
        self.requests.append(command)
        return 1, {
            "cmd": command["cmd"],
            "rid": 1,
            "status": 200,
            "attrs": [
                {
                    "id": attr["id"],
                    "val": self.values.get(
                        (command["ep"], command["cluster"], attr["id"]), 1
                    ),
                }
                for attr in command.get("attrs", [])
            ],
        }

    def report(self, mac: str, *values: tuple[int, int, int, int]) -> None:
        """Deliver a partial device report from the gateway."""
        entries = [
            {"ep": ep, "cluster": cluster, "id": attr, "val": value}
            for ep, cluster, attr, value in values
        ]
        for registered, listener in (
            call.args for call in self.api.add_report_listener.call_args_list
        ):
            if registered == mac:
                listener(entries)

    def writes(self) -> list[tuple[str, int, int, int]]:
        """Return command, endpoint, attribute/command ID, and written value."""
        return [
            (
                command["cmd"],
                command["ep"],
                command["cmdId"]
                if command["cmd"] == "zclCmd"
                else command["attrs"][0]["id"],
                command["cmdId"]
                if command["cmd"] == "zclCmd"
                else command["attrs"][0]["val"],
            )
            for command in self.requests
            if command["cmd"] != "readAttr"
        ]


@pytest.fixture
def wire(mock_api: MagicMock) -> Transport:
    """Mock only the device transport and version information."""
    transport = Transport(
        mock_api,
        values={(1, 65000, 2): "1.0", (1, 65000, 3): "2.0"},
    )
    mock_api.async_execute_command.side_effect = transport.execute
    mock_api.add_report_listener.side_effect = lambda *_: lambda: None
    mock_api.add_connection_state_listener.side_effect = lambda *_: lambda: None
    return transport


async def _setup(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
    model: str,
    *,
    child: bool = False,
) -> str:
    device_id = model + "0100000001"
    parent_id = "ZTHG20100000001" if child else device_id
    hass.config_entries.async_update_entry(
        mock_config_entry,
        data={**mock_config_entry.data, CONF_DEVICE_ID: parent_id},
        unique_id=parent_id,
    )
    if child:
        hass.config_entries.async_add_subentry(
            mock_config_entry,
            ConfigSubentry(
                subentry_type=SUBENTRY_TYPE_DEVICE,
                title=device_id,
                unique_id=device_id,
                data=MappingProxyType({CONF_DEVICE_ID: device_id, CONF_MAC: MAC}),
            ),
        )
    wire.api.device_id = parent_id
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_config_entry.state is ConfigEntryState.LOADED
    return device_id


def _entity(hass: HomeAssistant, device_id: str, unique: str) -> str:
    domain, key = unique.split(".", 1)
    unique_id = device_id if domain == "climate" else f"{device_id}_{domain}_{key}"
    if key == "refresh_device_info":
        unique_id = f"{device_id}_{key}"
    entity = er.async_get(hass).async_get_entity_id(domain, DOMAIN, unique_id)
    assert entity is not None
    return entity


def _state(hass: HomeAssistant, entity_id: str) -> State:
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def _call(hass: HomeAssistant, entity_id: str, action: str, **data: Any) -> None:
    await hass.services.async_call(
        entity_id.split(".", 1)[0],
        action,
        {ATTR_ENTITY_ID: entity_id, **data},
        blocking=True,
    )
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    (
        "reporting_model",
        "capability",
        "cluster",
        "attr",
        "raw",
        "battery_cluster",
        "battery_attr",
        "battery_raw",
        "percent",
    ),
    [
        ("OESAO", "water_detected", 61184, 1, 5, 1, 33, 151, "76"),
        ("OESAM", "door_open", 61184, 1, 1, 61184, 2, 77, "77"),
    ],
)
async def test_report_only_child(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
    reporting_model: str,
    capability: str,
    cluster: int,
    attr: int,
    raw: int,
    battery_cluster: int,
    battery_attr: int,
    battery_raw: int,
    percent: str,
) -> None:
    """Load without reading the child, then publish the first received reports."""
    device_id = await _setup(hass, mock_config_entry, wire, reporting_model, child=True)
    indicator = _entity(hass, device_id, f"binary_sensor.{capability}")
    battery = _entity(hass, device_id, "sensor.battery_level")
    assert _state(hass, indicator).state == STATE_UNKNOWN
    assert _state(hass, battery).state == STATE_UNKNOWN
    assert all(request.get("mac") != MAC for request in wire.requests)
    wire.report(
        MAC, (1, cluster, attr, raw), (1, battery_cluster, battery_attr, battery_raw)
    )
    assert _state(hass, indicator).state == "on"
    assert _state(hass, battery).state == percent


@pytest.mark.parametrize("initial_mode", [1, 4])
async def test_trv_alternates_profiles(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
    initial_mode: int,
) -> None:
    """Change projections on mode reports and keep child and registry identities."""
    wire.values.update(
        {(1, 65513, 28): initial_mode, (1, 65513, 18): 2200, (1, 65513, 0): 2000}
    )
    device_id = await _setup(hass, mock_config_entry, wire, "ZTTRV", child=True)
    registry = er.async_get(hass)
    climate = _entity(hass, device_id, "climate.main")
    assert climate == f"climate.{device_id.lower()}"
    assert registry.async_get(climate).translation_key == "thermostat"
    valve = _entity(hass, device_id, "valve.valve_state")
    battery = _entity(hass, device_id, "sensor.battery_level")
    orientation = _entity(hass, device_id, "select.display_orientation")
    thrust = _entity(hass, device_id, "select.motor_thrust")
    refresh = _entity(hass, device_id, "button.refresh_device_info")
    reset = _entity(hass, device_id, "button.reset_device")
    assert _state(hass, reset).attributes[ATTR_DEVICE_CLASS] == "restart"
    reported_mode = _entity(hass, device_id, "sensor.operating_mode")
    lock = _entity(hass, device_id, "switch.child_lock")
    if initial_mode == 4:
        assert not any(
            command.get("mac") == MAC
            and command["cluster"] == 65513
            and command["attrs"][0]["id"] in {0, 15, 16, 17, 18, 19, 90}
            for command in wire.requests
        )
    wire.requests.clear()
    wire.report(MAC, (1, 65513, 28, 4), (1, 65513, 6, 0), (1, 65513, 0, 2150))
    await hass.async_block_till_done()
    assert _state(hass, climate).state == STATE_UNAVAILABLE
    assert _state(hass, lock).state == STATE_UNAVAILABLE
    assert _state(hass, reported_mode).state == STATE_UNAVAILABLE
    assert _state(hass, valve).state == "closed"
    assert _state(hass, valve).attributes["supported_features"] == 0
    assert all(
        _state(hass, e).state != STATE_UNAVAILABLE
        for e in (battery, orientation, thrust, refresh, reset)
    )
    assert all(
        command["attrs"][0]["id"] not in {0, 18}
        for command in wire.requests
        if command.get("mac") == MAC
    )
    await _call(hass, orientation, "select_option", option="inverted")
    await _call(hass, thrust, "select_option", option="high")
    await _call(hass, reset, "press")
    await _call(hass, refresh, "press")
    assert wire.writes() == [
        ("writeAttr", 1, 103, 1),
        ("writeAttr", 1, 104, 2),
        ("writeAttr", 1, 12, 1),
    ]
    registry.async_update_entity(climate, name="My radiator")
    wire.report(MAC, (1, 65513, 28, 8), (1, 65513, 18, 3000))
    await hass.async_block_till_done()
    climate_entry = registry.async_get(climate)
    valve_entry = registry.async_get(valve)
    assert climate_entry is not None and valve_entry is not None
    assert climate_entry.hidden_by is None
    assert climate_entry.name == "My radiator"
    assert valve_entry.hidden_by is er.RegistryEntryHider.INTEGRATION
    assert _state(hass, climate).state == "heat"
    assert _state(hass, climate).attributes["preset_mode"] == "on"
    assert _state(hass, valve).state == STATE_UNAVAILABLE
    await _call(hass, climate, "set_preset_mode", preset_mode="comfort")
    await _call(hass, climate, "set_temperature", temperature=21.5)
    assert wire.writes()[-3:] == [
        ("writeAttr", 1, 28, 6),
        ("writeAttr", 1, 18, 2150),
        ("writeAttr", 1, 28, 1),
    ]


async def test_ccz_shared_endpoint_and_shared_setpoint(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Keep independent outputs at endpoint 1 and project the shared setpoint."""
    wire.values.update(
        {(1, 65532, 1): 2, (1, 65532, 2): 1, (1, 65532, 14): 4500, (1, 65532, 18): 5000}
    )
    device_id = await _setup(hass, mock_config_entry, wire, "ZTCCY")
    mac = mock_config_entry.data[CONF_MAC]
    assert (
        _state(hass, _entity(hass, device_id, "sensor.output_temperature_1")).state
        == "50.0"
    )
    assert (
        _state(hass, _entity(hass, device_id, "sensor.output_temperature_2")).state
        == STATE_UNAVAILABLE
    )
    wire.report(mac, (1, 65532, 10, 0), (1, 65532, 11, 1))
    assert (
        _state(hass, _entity(hass, device_id, "binary_sensor.output_state_1")).state
        == "off"
    )
    assert (
        _state(hass, _entity(hass, device_id, "binary_sensor.output_state_2")).state
        == "on"
    )
    setpoint = _entity(hass, device_id, "number.target_temperature")
    await _call(hass, setpoint, "set_value", value=55)
    assert wire.writes()[-1] == ("writeAttr", 1, 14, 5500)
    assert (
        _state(hass, _entity(hass, device_id, "sensor.target_temperature")).state
        == "55.0"
    )


async def test_roller_waits_for_position_report(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Use attribute writes and update the actual position from the device."""
    wire.values.update({(1, 65006, 1): 25})
    device_id = await _setup(hass, mock_config_entry, wire, "ZTWKR")
    cover = _entity(hass, device_id, "cover.power")
    await _call(hass, cover, "open_cover")
    await _call(hass, cover, "close_cover")
    await _call(hass, cover, "stop_cover")
    await _call(hass, cover, "set_cover_position", position=80)
    assert wire.writes() == [
        ("writeAttr", 1, 0, 0),
        ("writeAttr", 1, 0, 2),
        ("writeAttr", 1, 0, 1),
        ("writeAttr", 1, 1, 80),
    ]
    assert _state(hass, cover).attributes["current_position"] == 25
    mac = mock_config_entry.data[CONF_MAC]
    wire.report(mac, (1, 65006, 0, 0))
    assert _state(hass, cover).state == "opening"
    wire.report(mac, (1, 65006, 0, 2))
    assert _state(hass, cover).state == "closing"
    wire.report(mac, (1, 65006, 0, 1), (1, 65006, 1, 80))
    assert _state(hass, cover).attributes["current_position"] == 80


async def test_dimmer_uses_native_light_actions(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Use one command per action, including HA's native handling of zero."""
    device_id = await _setup(hass, mock_config_entry, wire, "ZTWKV")
    light = _entity(hass, device_id, "light.power")
    await _call(hass, light, "turn_on")
    await _call(hass, light, "turn_on", brightness_pct=64)
    assert _state(hass, light).attributes["brightness"] == 163
    await _call(hass, light, "turn_on", brightness_pct=0)
    assert wire.writes() == [
        ("zclCmd", 1, 1, 1),
        ("writeAttr", 1, 32, 64),
        ("zclCmd", 1, 0, 0),
    ]
    wire.report(mock_config_entry.data[CONF_MAC], (1, 65006, 0, 1), (1, 65006, 32, 0))
    assert _state(hass, light).state == "on"
    assert _state(hass, light).attributes["brightness"] == 0


async def test_valve_retains_device_timer_contract(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Reuse the timer bit encoding and debounce with the physical valve state."""
    device_id = await _setup(hass, mock_config_entry, wire, "ZTLGS", child=True)
    valve = _entity(hass, device_id, "valve.valve_state")
    timer = _entity(hass, device_id, "number.timer")
    await _call(hass, valve, "open_valve")
    assert _state(hass, valve).state == "open"
    await _call(hass, valve, "close_valve")
    wire.values[(1, 65006, 0)] = 0
    await _call(hass, timer, "set_value", value=3)
    await _call(hass, timer, "set_value", value=4)
    wire.report(MAC, (1, 65006, 9, 120))
    assert _state(hass, timer).state == "4.0"
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=4))
    await hass.async_block_till_done()
    assert wire.writes() == [
        ("writeAttr", 1, 0, 1),
        ("writeAttr", 1, 0, 0),
        ("writeAttr", 1, 9, 241),
        ("writeAttr", 1, 28, 9),
    ]


@pytest.mark.parametrize(
    ("model", "capability", "child", "request_fahrenheit", "expected", "display_class"),
    [
        pytest.param(
            "ZTCCY",
            "delta_temperature",
            False,
            3.0,
            (22, 2),
            "temperature_delta",
            id="whole-degree-delta",
        ),
        pytest.param(
            "ZTTRV",
            "temperature_offset",
            True,
            -2.0,
            (16, -110),
            "temperature_delta",
            id="tenth-degree-offset",
        ),
        pytest.param(
            "ZTCCZ",
            "target_temperature",
            False,
            132.0,
            (14, 5600),
            "temperature",
            id="whole-degree-target",
        ),
    ],
)
async def test_fahrenheit_numbers_write_on_celsius_grid(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
    model: str,
    capability: str,
    child: bool,
    request_fahrenheit: float,
    expected: tuple[int, int],
    display_class: str,
) -> None:
    """Convert absolute temperatures and corrections and send native steps."""
    hass.config.units = US_CUSTOMARY_SYSTEM
    device_id = await _setup(hass, mock_config_entry, wire, model, child=child)
    entity = _entity(hass, device_id, f"number.{capability}")
    er.async_get(hass).async_update_entity_options(
        entity, "number", {CONF_UNIT_OF_MEASUREMENT: UnitOfTemperature.FAHRENHEIT}
    )
    await hass.async_block_till_done()
    assert _state(hass, entity).attributes[ATTR_DEVICE_CLASS] == display_class
    assert (
        _state(hass, entity).attributes[ATTR_UNIT_OF_MEASUREMENT]
        == UnitOfTemperature.FAHRENHEIT
    )
    await _call(hass, entity, "set_value", value=request_fahrenheit)
    assert wire.writes() == [("writeAttr", 1, *expected)]


async def test_trv_climate_fahrenheit_writes_half_degree_steps(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Round a Fahrenheit climate setpoint to a device-supported half degree."""
    hass.config.units = US_CUSTOMARY_SYSTEM
    device_id = await _setup(hass, mock_config_entry, wire, "ZTTRV", child=True)
    await _call(
        hass,
        _entity(hass, device_id, "climate.main"),
        "set_temperature",
        temperature=71,
    )
    assert wire.writes() == [("writeAttr", 1, 18, 2150), ("writeAttr", 1, 28, 1)]


async def test_legacy_temperature_offset_keeps_tenth_degree_steps(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
) -> None:
    """Keep published thermostat corrections on the same native grid."""
    device_id = await _setup(hass, mock_config_entry, wire, "ZTTWZ")
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "number", DOMAIN, f"{device_id}_temperature_offset"
    )
    assert entity_id is not None
    registry.async_update_entity_options(
        entity_id, "number", {CONF_UNIT_OF_MEASUREMENT: UnitOfTemperature.FAHRENHEIT}
    )
    await hass.async_block_till_done()
    await _call(hass, entity_id, "set_value", value=-2.0)
    assert wire.writes() == [("writeAttr", 1, 16, -110)]


@pytest.mark.parametrize("model", ["ZTEIM", "ZTEIE"])
async def test_smart_plug_power_has_outlet_device_class(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    wire: Transport,
    model: str,
) -> None:
    """Keep registered smart plug entities and use HA's outlet and restart classes."""
    device_id = await _setup(hass, mock_config_entry, wire, model)
    registry = er.async_get(hass)
    power = registry.async_get_entity_id("switch", DOMAIN, f"{device_id}_power")
    reset = registry.async_get_entity_id("button", DOMAIN, f"{device_id}_reset_device")
    assert power is not None
    assert reset is not None
    assert _state(hass, power).attributes[ATTR_DEVICE_CLASS] == "outlet"
    assert _state(hass, reset).attributes[ATTR_DEVICE_CLASS] == "restart"
