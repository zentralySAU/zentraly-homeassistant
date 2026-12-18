# Automated quality checks

## Automated checks

Use Python 3.14. Run `script/setup` from this repository to install the locked development dependencies into its own `.venv`. In a multi-checkout workspace, set `UV_PROJECT_ENVIRONMENT=.venv` for uv commands so they never reuse Core's environment.

```bash
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync prek run --all-files
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync pytest --cov-report=json
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync python scripts/check_config_flow_coverage.py
UV_PROJECT_ENVIRONMENT=.venv uv run --no-sync python scripts/check_quality_baseline.py
```

The Home Assistant suite covers configuration, availability, direct and gateway routing, model-specific validation, report-only sensors, actuator commands, ZTTRV profile changes, Celsius wire precision and localization. The library suite exercises protocol, connection limits and model declarations independently.

The current development baseline has 409 passing HA tests with 94.23% overall coverage and 100% config-flow statement and branch coverage. The library has 141 passing tests. Use the local stable HA laboratory to verify real devices and the Marketplace installer with the intended release. The config flow must have 100% statement and branch coverage; overall integration coverage must remain at least 90%. Strict mypy, pylint and inherited Ruff rules are enforced by hooks. HACS Action and hassfest run independently in GitHub, without ignored checks. The Bronze audit distinguishes manual code review from measured validators; a checklist file alone cannot prove behavioral compliance.
