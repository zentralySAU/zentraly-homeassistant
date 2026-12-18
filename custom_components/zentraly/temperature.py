"""Match converted Home Assistant controls to the device's Celsius grid."""

from math import isfinite

from homeassistant.components.number import NumberDeviceClass, NumberEntity


def snap_converted_temperature(entity: NumberEntity, value: float) -> float:
    """Bring converted temperature settings to the nearest supported native step."""
    if (
        entity.device_class
        not in (NumberDeviceClass.TEMPERATURE, NumberDeviceClass.TEMPERATURE_DELTA)
        or entity.unit_of_measurement == entity.native_unit_of_measurement
        or not isfinite(value)
        or (step := entity.native_step) is None
    ):
        return value
    minimum = entity.native_min_value
    return minimum + round((value - minimum) / step) * step
