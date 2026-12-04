# Zentraly for Home Assistant

Local integration for Zentraly thermostats, gateways and child devices. Communication uses the separately published [zentraly Python library](https://github.com/zentralySAU/zentraly-python), currently pinned to 0.4.1.

## Status

Marketplace migration in progress. No stable integration release has been published yet. The automated suite passes against Home Assistant 2026.12.0. Physical-device and Marketplace installation validation are still required before release. The integration version is independent of the Python library version.

The complete integration and its tests were imported from the Core fork at `72e5607554b81764a1ea096f9482690c82053356`. This repository is the new development location. It includes binary sensor, button, climate, number, select, sensor and switch platforms, with model-dependent support and gateway/child routing.

## Installation and setup

Once a release is available, add `zentralySAU/zentraly-homeassistant` to Home Assistant Marketplace as an **Integration**, install it, and add **Zentraly** under Settings > Devices & services. Catalog submission is tracked separately from installation by repository URL.

Direct devices support Zeroconf discovery or manual IPv4 setup with device ID and password. Passwords have exactly six ASCII letters/digits and are normalized to uppercase. The local connection uses port 80. Gateway children are added by selecting a compatible configured parent and supplying the child's identifiers; they share the parent's connection. Zeroconf behavior after Marketplace installation still needs physical verification.

Use the integration's Reconfigure action to change a parent's IPv4 address. The new address is checked against its MAC before saving. Existing child relationships are retained. Protocol-based verification of the device ID is a separate pending improvement.

## Updates and removal

Install released updates through Marketplace and restart Home Assistant when requested. To remove the integration, delete its configured entries in Devices & services, then remove the repository installation from Marketplace and restart when requested. Back up the configuration before changing from an existing Core development installation; do not run both copies of the `zentraly` domain together.

## Documentation and support

The imported [complete Core reference](docs/core-reference.md) contains the model and feature inventory and is retained for migration. Marketplace-specific user documentation is still being finalized. Report reproducible problems in this repository's [issues](https://github.com/zentralySAU/zentraly-homeassistant/issues); remove passwords and identifying network/device information from logs before sharing them.

## Development

Use Python 3.14 and an isolated environment (`UV_PROJECT_ENVIRONMENT=.venv uv sync --locked`), then `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy custom_components/zentraly`, and `uv run pylint custom_components/zentraly`. Run all local hooks with `uv run prek run --all-files`.

The [quality baseline](docs/quality.md) preserves Bronze as an internal minimum, without claiming an official custom-integration tier. HACS and hassfest validation run in GitHub Actions. Physical-device tests and catalog admission are tracked in the repository issues.

## License

Apache-2.0. The integration retains code originating in the Zentraly development fork of Home Assistant Core; see [LICENSE](LICENSE).
