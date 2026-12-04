# Zentraly for Home Assistant

Control supported thermostats, boiler modules, a radiator, smart plugs, switches and gateways from [Zentraly](https://zentraly.com). Zentraly manufactures smart-home devices for heating, lighting and electrical control.

The integration communicates locally over WebSocket using the open-source [zentraly Python library](https://github.com/zentralySAU/zentraly-python), pinned to **0.4.1**. Home Assistant does not use a Zentraly cloud account to control the devices. Initial device provisioning and the device password are managed in the Zentraly app.

## Status and compatibility

Marketplace migration is in progress. The **0.1.0b1 prerelease** is the first Marketplace installation candidate; it is not a stable release. Catalog inclusion and physical-device validation are pending. The supported automated baseline is **Home Assistant 2026.12.0**, Python 3.14.2 or newer. The integration version is independent of the Python library version.

The complete integration and 391 tests were imported from the Core development fork. All seven platforms are retained: binary sensor, button, climate, number, select, sensor and switch. Support depends on the model. The integration is maintained by zentralySAU and is a community/custom integration, not an integration shipped or certified by Home Assistant.

## Install and configure

Read the [installation and removal guide](docs/installation.md) for prerequisites, Marketplace installation, discovery, manual IP setup, child devices, password recovery, IP changes and removal.

<!-- ha-marketplace:exclude-start -->
Add this repository as an **Integration** in Home Assistant Marketplace and enable prereleases to select **0.1.0b1**:

[Open Zentraly in Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=zentralySAU&repository=zentraly-homeassistant&category=integration)

After installation, add **Zentraly** from **Settings > Devices & services > Add integration**.
<!-- ha-marketplace:exclude-end -->

## Supported devices and operation

- [Supported models, parent/child combinations and features](docs/devices.md).
- [State updates, actions, limitations and troubleshooting](docs/operation.md).
- [Internal Bronze quality audit](docs/bronze-audit.md) and [quality policy](docs/quality.md).
- [Developer setup and isolated stable-HA testing](docs/testing.md).

## Support

Report problems in this repository's [issue tracker](https://github.com/zentralySAU/zentraly-homeassistant/issues). Include HA/integration/library versions, device model, setup method and reproduction steps. Remove passwords and private network/device identifiers from logs before sharing them. See the [troubleshooting guide](docs/operation.md#troubleshooting) first.

## Development

Use `script/setup` to prepare an isolated `.venv`; it prevents this multi-checkout workspace from reusing the Core environment. Run `UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync pytest` and `UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync prek run --all-files`.

The quality workflow enforces the full test suite, overall coverage of at least 90%, complete configuration-flow statement/branch coverage and strict mypy. HACS and hassfest run separately without ignored checks. Bronze is our minimum internal baseline; custom integrations do not receive an official Bronze tier.

## License

Apache-2.0. This integration retains code developed in the Zentraly fork of Home Assistant Core. See [LICENSE](LICENSE).
