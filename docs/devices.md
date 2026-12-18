# Supported models and features

## Models

**Direct** means automatic discovery or manual setup by IP. **Gateway** means setup as a child of a ZTHZB, ZTHG2, or ZTAAK. For models listed as **Direct or Gateway**, Home Assistant supports only the connection method used to set up the device in the Zentraly app. If you paired the device with a gateway in the app, add it as a child of that gateway in Home Assistant. If you set it up directly on your network in the app, use discovery or manual IP setup in Home Assistant. Available controls depend on the device model, and model support depends on your installed [integration release](https://github.com/zentralySAU/zentraly-homeassistant/releases).

| Model | Device | Product code(s) | Setup |
| --- | --- | --- | --- |
| ZTTIN | Wireless Wi-Fi thermostat | 10001880 | Direct |
| ZTTWZ | Zentraly Home Wi-Fi thermostat | 10002026 | Direct or Gateway |
| ZTMWZ | Mini Wi-Fi thermostat | 10001988, 10001986 | Direct or Gateway |
| ZTTZB | Zentraly Home thermostat | 10001872 | Gateway |
| ZTAAI | Zentraly Home Mini thermostat | 10002705 | Gateway |
| ZTTRV | Thermostatic radiator valve | 10001981 | Gateway |
| ZTREA | Broen E Smart electric radiator | 10001827, 10001828, 10001830 | Direct |
| ZTBIN | Wireless boiler extension | 10001880 | Child of ZTTIN |
| ZTBZB | Zentraly Home boiler module | 10001873 | Gateway |
| ZTBZH | Zentraly Home Mini boiler module | 10002710 | Gateway |
| ZTIIO | Boiler monitor | 10002711 | Direct or Gateway |
| ZTHKA | Zone controller | 10001892 | Gateway |
| ZTHKV | Dual zone controller | 10002701 | Gateway |
| ZTMTZ | Multizone controller | 10001874 | Gateway |
| ZTCCZ | CCZ 4.4 controller | 10001885 | Direct |
| ZTCCY | CCZ 8.8 controller | 10001886 | Direct |
| ZTEIM | Mini Wi-Fi smart plug | 10002025 | Direct |
| ZTEIE | Kinetic Wi-Fi smart plug | 10002006 | Direct or Gateway |
| ZTIKS | Kinetic Wi-Fi switch | 10001901 | Direct |
| ZTIKD | Dual Kinetic Wi-Fi switch | 10001893 | Direct |
| ZTHKD | Dual Kinetic switch | 10002005 | Gateway |
| ZTWKC | Kinetic Wi-Fi dry-contact switch | 10001960 | Direct |
| ZTWKV | Kinetic Wi-Fi dimmer | 10001921 | Direct |
| ZTWKR | Kinetic Wi-Fi roller shade controller | 10002762 | Direct |
| ZTLGS | Irrigation valve | 10002668 | Gateway |
| ZTPRD | Kinetic Wi-Fi pump controller | 10002031 | Direct |
| OESAO | Water detector | 10002647 | Gateway |
| OESAM | Opening sensor | 10002700 | Gateway |
| ZTAAM | Smart Plug repeater | 10002872 | Gateway |
| ZTHZB | Zentraly Home gateway | 10001871 | Direct |
| ZTHG2 | Zentraly Home Plus gateway | 10002648 | Direct |
| ZTAAK | Zentraly Home Lite gateway | 10002699 | Direct |

Each device uses its device ID as its default name. Device information includes its commercial model name, model code followed by its associated product codes, MAC address, and firmware and hardware versions when available.

## Supported functionality

Entities depend on the device model. Configuration controls are grouped as configuration entities; diagnostic readings are identified as diagnostic entities where applicable.

### Thermostats and radiator

ZTTIN, ZTTWZ, ZTMWZ, ZTTZB, ZTAAI, and ZTREA provide a climate entity with current and target temperature, heating demand, off/manual/automatic modes, and the Away preset. The target range is 5–30 °C in 0.5 °C steps. The models listed in this paragraph also report current humidity, except ZTREA.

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

ZTBIN, ZTTWZ, ZTBZB, ZTBZH, and ZTIIO expose the output type: **On/Off** or **OpenTherm**. OpenTherm features are available when the device reports an OpenTherm connection and the corresponding readings are available.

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

- **Power** outlet switch and **Operation mode** selection.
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

### Kinetic switches

ZTIKS and ZTWKC have one channel. ZTIKD and ZTHKD have two independently controlled channels. Each channel provides:

- **Power** on ZTIKS, **Dry contact** on ZTWKC, or **Output 1** and **Output 2** on ZTIKD and ZTHKD.
- **Operation mode**, with **Manual** and **Auto** options.
- **Return to schedule**.
- **Automatic shut-off** enable switch.
- **Automatic shut-off duration**, from 1 to 30 minutes in one-minute steps.

Turning a channel on or off selects manual mode for that channel. Automatic shut-off duration is a stored setting used by the device each time the channel turns on. It is not a remaining-time countdown and does not change the operation mode when edited.

The Wi-Fi models provide one shared Wi-Fi signal sensor. All four models provide a device reset button. Home Assistant does not simulate their shut-off timers or initiate recovery actions after power loss.

### Gateways

ZTHZB, ZTHG2, and ZTAAK provide **Always-on LED** and **Reset device**. The LED control is a configuration entity. A gateway can therefore have only configuration entities and a reset button while still serving as the connection for its children.


## Parent and child combinations

- **ZTTIN** accepts one **ZTBIN** child.
- **ZTHZB, ZTHG2 and ZTAAK** accept the models marked **Gateway** or **Direct or Gateway** in the model list. The integration imposes no numerical child limit on these gateways.
- For dual-role models, register the device once using its role in the Zentraly app.

The library's device catalog defines supported models, discovery, polling and child compatibility. Home Assistant exposes the platforms supported by each model. No cloud account is used for runtime control. [Setup instructions](installation.md) explain how to obtain credentials and add either role.


## Thermostatic radiator valve

ZTTRV normally exposes climate with Away, Comfort, Antifreeze, and On presets. On uses a fixed target of 30 °C. The other preset temperatures can be configured separately. The thermostat reports the effective target.

When the device enters Slave mode, the integration hides and blocks climate and its thermostat settings. It shows a read-only valve with open and closed states. The battery sensor, reset, refresh device information, display orientation, and motor thrust remain available. The device switches into Slave mode itself. Home Assistant receives the change through its state updates. The presets are localized in English and Spanish, including Latin American Spanish. Hidden entities may still be listed in the entity registry or in dashboards configured manually. Their IDs and preferences are preserved when the device changes mode.

## Lighting, curtains and irrigation

ZTWKV has a dimmable light entity. Power and brightness are controlled separately on the device. A brightness change turns the light on and selects manual mode. A standard HA light action with zero brightness turns the light off. The light can still report that it is on with zero brightness.

ZTWKR provides a curtain entity with open, close, stop, and position from 0% (closed) to 100% (open). The position follows the device's reports. The reverse-direction setting configures the motor; the integration does not invert its position.

ZTLGS provides a water valve with open and close actions, a timer, automatic closure settings, battery, and separate daily and monthly water usage sensors in liters.

## Zones, outputs and pumps

ZTHKA and ZTHKV show valve demand as binary sensors with valve icons and provide a closing delay. ZTHKV offers independent reversal settings for both valves. ZTMTZ shows boiler demand, pump output, and six valve demand indicators, with the corresponding reversal settings and boiler and pump delays.

The two CCZ controllers expose four outputs. A read-only target temperature appears with the main entities. The same setpoint can be edited under configuration. ZTCCY exposes the measured temperature of each outlet when that outlet is set to domestic hot water. ZTCCZ reports supply and return temperatures separately.

ZTPRD measures voltage, current, power, and daily energy. It provides a **Pump** switch, timer, and settings for limits, protection delays, calibration factors and retry attempts. The pump controller carries out those functions on the device.

## Report-only sensors and repeater

OESAO reports water detection and battery level. OESAM reports opening and battery level. These sensors have no read commands. Their values start unknown until a report arrives. Adding one to the gateway validates the entered identity and parent connection, but cannot confirm the sensor's reply.

ZTAAM provides reset, version information and a status LED setting.
