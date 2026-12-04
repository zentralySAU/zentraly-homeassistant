# Development and stable-HA testing

## Automated checks

Use Python 3.14. Run `script/setup` from this repository to install the locked development dependencies into its own `.venv`. In a multi-checkout workspace, set `UV_PROJECT_ENVIRONMENT=.venv` for uv commands so they never reuse Core's environment.

```bash
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync prek run --all-files
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync pytest --cov-report=json
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync python scripts/check_config_flow_coverage.py
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync python scripts/check_quality_baseline.py
```

The full suite retains 391 tests. The config flow must have 100% statement and branch coverage; overall integration coverage must remain at least 90%. Strict mypy, pylint and inherited Ruff rules are enforced by hooks. HACS Action and hassfest run independently in GitHub, without ignored checks. The Bronze audit distinguishes manual code review from measured validators; a checklist file alone cannot prove behavioral compliance.

## Stable runtime laboratory

The test runtime uses the official **Home Assistant 2026.12.0** package from PyPI. This is the latest stable release checked on December 4, 2026, and the minimum supported version for this integration. It is not an editable install of our Core fork.

Prepare it from the integration repository:

```bash
.venv/bin/python3 scripts/stable_lab.py setup
```

By default it creates the sibling directory `../zentraly-ha-stable`, with its own virtual environment, a pinned project/lockfile and two separate configurations:

| Configuration | Zentraly source | Purpose |
| --- | --- | --- |
| `config-development` | Symlink to this repository's custom component | Develop and test real devices against stable HA. |
| `config-marketplace` | Nothing preloaded | Install a reviewed release through the actual Marketplace path. |

Each configuration has independent onboarding, users, entries and storage. The script preserves existing configuration files and refuses to replace a different component/project unexpectedly. Do not copy Core's `.storage` into either configuration. The laboratory contains local HA data and belongs outside all public repositories.

Verify the runtime and inspect which component would be used:

```bash
.venv/bin/python3 scripts/stable_lab.py verify --mode development
.venv/bin/python3 scripts/stable_lab.py verify --mode marketplace
```

The verification checks the installed HA version, confirms that its module comes from the lab environment, and rejects a built-in Zentraly component. The initial Marketplace configuration must have no Zentraly component before installation. After installation, record the actual package version and file location.

To check configuration without starting the server:

```bash
.venv/bin/python3 scripts/stable_lab.py check --mode development
.venv/bin/python3 scripts/stable_lab.py check --mode marketplace
```

## Run the user interface

Both configurations use **port 8124**, so run only one at a time. The launcher supplies HA's native `SETUP_PORT=8124` bootstrap setting instead of a YAML HTTP change requiring confirmation. An existing HTTP configuration stored by HA still takes precedence; manage later address changes through HA's own interface. From the saved VS Code workspace use **Run Task > Zentraly: HA estable desarrollo** or **Zentraly: HA estable Marketplace**. Alternatively:

```bash
.venv/bin/python3 scripts/stable_lab.py run --mode development
# Or, in a different session after stopping the first:
.venv/bin/python3 scripts/stable_lab.py run --mode marketplace
```

Open `http://localhost:8124`, or forward port 8124 when VS Code runs remotely. Complete onboarding independently for each configuration. Stop the server with Ctrl+C. The launcher restarts HA when it exits with its restart-request code (100); other failures are surfaced instead of retried.

Before connecting physical devices, stop any other HA instance controlling the same devices, including the old Core server. Different HTTP ports do not prevent simultaneous connections to a physical gateway. The setup and verify commands do not start a persistent server or control devices.

## Marketplace installation test

The development symlink validates the integration against stable HA, not Marketplace's installer. Use the clean configuration for the installer test after an owner-approved prerelease is available:

1. Start the Marketplace configuration and complete onboarding.
2. Confirm Zentraly has not been preloaded, then follow the [Marketplace installation guide](installation.md#install-through-marketplace).
3. Record the release, dependency version, installed file location, translations and images.
4. Test first setup, restart, update and removal without replacing files manually.
5. Keep this result separate from the 391 automated tests and from direct-source development results.

## Physical validation

The [publication checklist](https://github.com/zentralySAU/zentraly-homeassistant/issues/1) tracks clean installation and hardware tests. The [Zeroconf issue](https://github.com/zentralySAU/zentraly-homeassistant/issues/2) tracks discovery after installation, duplicate handling, restart, reconnect and DHCP address changes with real devices. Record sanitized results, model/firmware and topology. Neither automated mocks nor a configuration check closes those tasks.
