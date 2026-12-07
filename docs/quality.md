# Quality baseline

Zentraly uses the Home Assistant Bronze rules as its minimum internal quality baseline. This is not an official Marketplace certification or quality-scale award. The inherited rule inventory lives in `custom_components/zentraly/quality_scale.yaml`.

Every change must preserve device behavior, independent platform support, gateway/child routing and endpoint isolation. Keep the complete test suite and 100% statement/branch coverage for the configuration flow. Overall coverage must not fall below 90%.

The [Bronze audit](bronze-audit.md) checks every applicable rule against the packaged integration and public guides. Before each stable release, confirm that this evidence remains valid. Exceptions require an explicit reason. Higher-tier completed rules should be preserved. Legacy `done` entries are a starting inventory, not a substitute for the Marketplace audit.

Run tests, Ruff, mypy, pylint, pre-commit, hassfest and HACS validation. Do not ignore HACS checks to obtain catalog admission. Test real discovery separately before declaring physical-device compatibility verified.

For this multi-checkout workspace, explicitly set `UV_PROJECT_ENVIRONMENT=.venv` when invoking uv, so the Core environment is never reused.

Migration check (2026-12-04): all 391 imported tests pass against the published HA 2026.12.0 wheel in an isolated environment. Total coverage is 93.35%, with complete statement and branch coverage for config flow, coordinator and shared entity. The owner subsequently confirmed physical-device testing on December 7, 2026; no model/firmware-specific test matrix was supplied.

Strict mypy is enabled in pyproject.toml and enforced by the same local/CI hooks. Initial GitHub HACS, hassfest and quality workflows also passed.

The quality workflow also checks the internal Bronze artifacts and standalone documentation links using `scripts/check_quality_baseline.py`. Physical validation and actual Marketplace installation remain independent release gates.
