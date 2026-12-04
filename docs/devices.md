# Supported models and features

## Models

| Model | Device | Setup | Channels |
| --- | --- | --- | --- |
| ZTTIN | Wireless Wi-Fi thermostat | Zeroconf or manual IP; supports one ZTBIN child | 1 |
| ZTBIN | Wireless boiler device | Child of ZTTIN | 1 |
| ZTTWZ | Zentraly Home Wi-Fi thermostat | Zeroconf, manual IP, or child of a gateway | 1 |
| ZTMWZ | Zentraly Home mini Wi-Fi thermostat | Zeroconf, manual IP, or child of a gateway | 1 |
| ZTTZB | Zentraly Home thermostat | Child of a gateway | 1 |
| ZTAAI | Zentraly Home mini thermostat | Child of a gateway | 1 |
| ZTREA | Electric radiator | Zeroconf or manual IP | 1 |
| ZTEIM | Zentraly mini smart plug | Zeroconf or manual IP | 1 |
| ZTEIE | Zentraly Home Kinetic Wi-Fi smart plug | Zeroconf, manual IP, or child of a gateway | 1 |
| ZTIKS | Kinetic Wi-Fi switch | Zeroconf or manual IP | 1 |
| ZTIKD | Dual Kinetic Wi-Fi switch | Zeroconf or manual IP | 2 |
| ZTBZB | Zentraly Home boiler module | Child of a gateway | 1 |
| ZTBZH | Zentraly Home mini boiler module | Child of a gateway | 1 |
| ZTHZB | Zentraly Home gateway | Zeroconf or manual IP; supports seven child models | — |
| ZTHG2 | Zentraly Home Plus gateway | Zeroconf or manual IP; supports seven child models | — |
| ZTAAK | Zentraly Home Light gateway | Zeroconf or manual IP; supports seven child models | — |

In this table, a gateway is ZTHZB, ZTHG2, or ZTAAK. Other parent-child combinations are not supported. Each ZTIKD channel has independent controls. Gateways provide configuration controls and a reset button; they do not require a primary control entity.

Each device uses its device ID as its default name. Device information includes its commercial model name, model code, MAC address, and firmware and hardware versions when available.

## Supported functionality

Entities depend on the device model. Configuration controls are grouped as configuration entities; diagnostic readings are identified as diagnostic entities where applicable.

### Thermostats and radiator

ZTTIN, ZTTWZ, ZTMWZ, ZTTZB, ZTAAI, and ZTREA provide a climate entity with current and target temperature, heating demand, off/manual/automatic modes, and the Away preset. The target range is 5–30 °C in 0.5 °C steps. All supported thermostats also report current humidity. ZTREA does not provide a humidity reading.

Changing the target temperature puts the device into manual mode. If a `climate.set_temperature` action also specifies `hvac_mode`, that mode is applied after the temperature. Automatic mode uses the device's own schedule; Home Assistant does not edit that schedule.

For the thermostats, Away displays the target temperature reported by the thermostat. Their separate **Away temperature** configuration control sets the value used by the device. Changing that control does not itself activate Away.

ZTREA follows the same Away behavior: its climate entity displays the effective target reported by the device. It does not expose the thermostat configuration controls listed below.

All climate models provide **Child lock** and **Reset device**. ZTTIN, ZTTWZ, ZTMWZ, and ZTREA provide **Always-on display**. ZTTWZ, ZTMWZ, and ZTREA expose Wi-Fi signal power when connected directly. ZTTZB and ZTAAI provide a separate battery sensor with a percentage from 0 to 100; battery is not an attribute of the climate entity.

### Thermostat configuration

ZTTIN, ZTTWZ, and ZTMWZ provide the following configuration controls. ZTTZB and ZTAAI provide **Away temperature** and **Temperature correction**, but do not provide display brightness or display selection.

| Control | Values | Behavior |
| --- | --- | --- |
| Away temperature | 5–30 °C, step 1 °C | Configures the device's Away setpoint |
| Temperature correction | −6–6 °C, step 0.1 °C | Correction applied by the device |
| Display brightness | 0–100%, step 1% | Available while Always-on display is enabled |
| Display selection | Temperature or Time | Available while Always-on display is enabled |

Home Assistant reads existing settings from the device instead of supplying preset defaults. Temperature correction is a separate number entity; the climate entity does not apply an additional correction. Disabling Always-on display makes the brightness and display selection controls unavailable.

### Boiler and OpenTherm features

ZTBIN, ZTTWZ, ZTBZB, and ZTBZH expose the output type: **On/Off** or **OpenTherm**. OpenTherm features are available when the device reports an OpenTherm connection and the corresponding readings are available.

| Entity type | OpenTherm features |
| --- | --- |
| Sensors | Error ID, central heating setpoint, modulation level, central heating water pressure, domestic hot water flow rate, feed temperature, domestic hot water temperature, and domestic hot water setpoint |
| Binary sensors | Heating water active, domestic hot water enabled, and winter mode |
| Switch | Comfort mode |
| Button | Reset boiler |

These setpoint sensors are readings, not controls for changing boiler setpoints. ZTBIN, ZTBZB, and ZTBZH also provide a **Boiler** binary sensor, **Forced mode**, and **Reset device**. ZTBIN additionally provides an RSSI signal sensor.

ZTBZB and ZTBZH provide **Boiler ignition delay** and **Boiler shutdown delay**, each from 0 to 10 minutes in one-minute steps. Zero is a normal setting. These configuration parameters apply to both On/Off and OpenTherm outputs. Home Assistant writes the selected value; the device controls the timing.

The gateways and the battery-powered thermostats do not expose OpenTherm entities.

### Smart plugs

ZTEIM and ZTEIE provide:

- **Power** switch and **Operation mode** selection.
- Voltage, current, power, daily energy, and Wi-Fi signal sensors.
- **Always-on LED** and **Return to schedule** settings.
- High-voltage, low-voltage, and high-power protection switches with separate limit controls.
- **Timer** and **Reset device**.

| Setting | Range | Step |
| --- | --- | --- |
| High voltage limit | 245–265 V | 5 V |
| Low voltage limit | 150–190 V | 5 V |
| High power limit | 200–2200 W | 50 W |
| Timer | 1–1440 minutes | 1 minute |

ZTEIE additionally provides **Disconnect on error** as a configuration switch. Editing it changes that parameter on the device without adding recovery logic in Home Assistant.

Wi-Fi signal is omitted when ZTEIE is configured as a child. Electrical power measurements remain available.

The protection settings are handled by the device. Configuring them does not create an independent protection automation in Home Assistant.

The operation mode selector allows **Manual** and **Auto**. **Timer** can appear as a reported mode and is activated by programming the timer rather than selecting it directly. Timer changes are sent after a three-second delay so successive edits can be combined. This operational timer can display a remaining duration.

### ZTIKS and ZTIKD switches

ZTIKS has one channel and ZTIKD has two independently controlled channels. Each channel provides:

- **Power**.
- **Operation mode**, with **Manual** and **Auto** options.
- **Return to schedule**.
- **Automatic shut-off** enable switch.
- **Automatic shut-off duration**, from 1 to 30 minutes in one-minute steps.

Turning a channel on or off selects manual mode for that channel. Automatic shut-off duration is a stored setting used by the device each time the channel turns on. It is not a remaining-time countdown and does not change the operation mode when edited.

Both models provide one shared Wi-Fi signal sensor and a device reset button. Home Assistant does not simulate their shut-off timers or initiate recovery actions after power loss.

### Gateways

ZTHZB, ZTHG2, and ZTAAK provide **Always-on LED** and **Reset device**. The LED control is a configuration entity. A gateway can therefore have only configuration entities and a reset button while still serving as the connection for its children.


## Parent and child combinations

- **ZTTIN** accepts one **ZTBIN** child.
- **ZTHZB, ZTHG2 and ZTAAK** accept **ZTTWZ, ZTTZB, ZTBZB, ZTAAI, ZTBZH, ZTEIE and ZTMWZ**. The integration imposes no numerical child limit on these gateways; physical/network constraints still apply.
- Other combinations are unsupported. A model that supports both direct and child setup must be configured once, in the selected role.

The library's device catalog defines supported models, discovery, polling and child compatibility. Home Assistant exposes the platforms supported by each model. No cloud account is used for runtime control. [Setup instructions](installation.md) explain how to obtain credentials and add either role.
