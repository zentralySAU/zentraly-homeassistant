# Zentraly for Home Assistant

Control [Zentraly](https://zentraly.com/) thermostats, boiler modules, smart plugs, dimmers, roller shades, irrigation valves, and other supported devices from Home Assistant. View readings on your dashboard and use device states and controls in automations. Communication runs locally on your network without a Zentraly cloud account in Home Assistant.

## Install Zentraly

Requires **Home Assistant 2026.12.0 or later**.

<!-- ha-marketplace:exclude-start -->
Open **Settings > Marketplace**, search for **Zentraly**, and select **Install**.

[![Open Zentraly in Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=zentralySAU&repository=zentraly-homeassistant&category=integration)
<!-- ha-marketplace:exclude-end -->

Restart Home Assistant if prompted, then add your devices under **Settings > Devices & services**.

## Add your devices

### Before you begin

- Set up the device in the Zentraly app.
- Connect the device to the same local network as Home Assistant. For a child device, connect its parent to that network.

Open **Device information** in the Zentraly app to find the device ID and six-character device password.

### Add a device discovered on your network

Under **Discovered** in **Devices & services**, select your Zentraly device and enter its device password. Supported direct-network devices are discovered automatically when Home Assistant can receive their local discovery announcements.

### Add a device by IP address

Select **Add integration > Zentraly > Add a device by IP address**. Enter the device's local IPv4 address, its full device ID, and its device password.

### Add a child device

1. Pair the child with its compatible gateway or thermostat following the instructions for your model.
2. Add the parent to Home Assistant first.
3. Select **Add integration > Zentraly > Add a child device**, then choose the parent. If Home Assistant first shows **Configure another instance of Zentraly**, select it to open the setup menu.
4. Enter the **child's device ID and MAC address**. Keep all 12 or 16 hexadecimal digits of the MAC address. You can assign a name and area after adding it.

## Supported devices

See the [full model list](docs/devices.md#models) for product codes and setup methods, and the [device features](docs/devices.md#supported-functionality) for available controls and readings.

## Help and support

- Visit the [Zentraly website](https://zentraly.com/) for product information and help setting up devices in the Zentraly app.
- See the [setup guide](docs/installation.md#add-a-discovered-device) for password changes, IP changes, and device removal.
- For Home Assistant integration help, see [troubleshooting](docs/operation.md#troubleshooting) or [report an issue](https://github.com/zentralySAU/zentraly-homeassistant/issues). Include your device model and Home Assistant and integration versions.

## License

[Apache 2.0](LICENSE). This integration retains code developed in the Zentraly fork of Home Assistant Core.
