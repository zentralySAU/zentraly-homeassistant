"""Map device capabilities to Home Assistant platforms."""

from homeassistant.const import Platform
from zentraly import (
    AttributeCommands,
    BinarySensorCapability,
    ButtonCapability,
    ClimateCapability,
    DeviceModel,
    NumberCapability,
    SelectCapability,
    SensorCapability,
    SwitchCapability,
    get_device_commands,
    get_device_model,
)


def get_device_platforms(device_id: str) -> frozenset[Platform]:
    """Select platforms without duplicating the library's model catalog."""
    model = get_device_model(device_id)
    if model is DeviceModel.UNKNOWN:
        return frozenset()
    commands = get_device_commands(model)
    if isinstance(commands, AttributeCommands):
        platforms = {Platform(field.platform) for field in commands.attributes}
        if commands.reads_device_info:
            platforms.add(Platform.BUTTON)
        return frozenset(platforms)
    capabilities = commands.capabilities
    return frozenset({Platform.BUTTON}) | frozenset(
        platform
        for capability_type, platform in (
            (BinarySensorCapability, Platform.BINARY_SENSOR),
            (ButtonCapability, Platform.BUTTON),
            (ClimateCapability, Platform.CLIMATE),
            (NumberCapability, Platform.NUMBER),
            (SelectCapability, Platform.SELECT),
            (SensorCapability, Platform.SENSOR),
            (SwitchCapability, Platform.SWITCH),
        )
        if any(isinstance(capability, capability_type) for capability in capabilities)
    )
