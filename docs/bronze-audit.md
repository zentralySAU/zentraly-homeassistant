# Internal Bronze audit

Updated December 18, 2026. Test baseline is Home Assistant **2026.12.0**. The expanded integration uses Python library **0.5.0**. The previous stable release 0.1.0 uses **0.4.1**.

This is an internal application of the [Home Assistant Bronze rules](https://contributors.home-assistant.io/core/quality-scale/rules/) to a custom integration. It is not an official tier, Core acceptance or hardware certification. Review each rule independently; a successful validator cannot establish every behavioral requirement.

## Rule-by-rule result

| Rule | Result | Evidence and scope |
| --- | --- | --- |
| `action-setup` | Exempt | No custom service actions are registered. `actions.py` translates errors for standard entity actions. |
| `appropriate-polling` | Code review passes | HA coordinator uses a five-minute fallback; library model policy disables periodic reads for battery devices and gateways. Entry polling preferences are respected. Hardware suitability is a separate test. |
| `brands` | Custom-integration equivalent passes | Packaged PNG icons at 256×256 and 512×512, and logos at 512×256 and 1024×512, are present and readable. HACS/hassfest validate packaging. Core's separate brands-repository requirement is replaced by the documented custom-integration `brand/` mechanism; no upstream brand approval is claimed. |
| `common-modules` | Code review passes | Shared coordinator, entity base, typed models and constants have dedicated modules; platform behavior remains separate. |
| `config-flow` | Code review and tests pass | UI discovery, manual setup, child subentries, reauthentication and IPv4 reconfiguration; English, Spanish and Latin American Spanish are bundled. Forms preserve submitted values after recoverable errors. |
| `config-flow-test-coverage` | Measured pass | `config_flow.py`: **315/315 statements and 138/138 branches**, no missing statements/branches. Tests cover happy paths, recoverable connection/authentication errors, duplicate rejection and terminal success/abort outcomes. No options/import flow exists. |
| `dependency-transparency` | Public provenance checked | `zentraly==0.5.0` is pinned by the expanded integration. The Python package uses Apache-2.0 and has public source and a Trusted Publishing workflow in `zentraly-python`. |
| `docs-actions` | Exempt | No custom service actions. Standard entity operations and their effects are described in [operation](operation.md#actions-and-automations). |
| `docs-conditions` | Exempt | No custom conditions. Standard HA entity/state conditions remain available. |
| `docs-high-level-description` | Documentation review passes | README describes the brand, products, local connection and separate library, and links to zentraly.com. |
| `docs-installation-instructions` | Documentation review passes | [Installation](installation.md) lists app/device/network prerequisites, Marketplace package installation, discovery/manual/child paths, credentials and supported addresses. Real installer/discovery validation is tracked separately. |
| `docs-removal-instructions` | Documentation review passes | [Removal](installation.md#remove-a-child-or-parent) describes child/parent removal, package uninstall/restart and distinction from physical reset/unpairing. |
| `docs-triggers` | Exempt | No custom triggers. Standard time/state triggers can act on entities. |
| `entity-event-setup` | Code review and regression tests pass | Entity subscriptions are created in HA's added-to-hass lifecycle and removed through coordinator/removal hooks; entry subscriptions have unload cleanup. |
| `entity-unique-id` | Code review passes | Every platform uses stable device identity/capability; multi-channel entities include channel identity. |
| `has-entity-name` | Code review passes | The shared entity and platforms opt into entity naming; climate's main feature uses the device name. |
| `runtime-data` | Code review and strict types pass | Typed `ConfigEntry[ZentralyData]` stores runtime objects and is consumed by platforms. |
| `test-before-configure` | Code review and flow tests pass | Parent authentication/MAC read and the model-specific child checks precede entry/subentry persistence. Report-only children require the parent connection and identity checks. Failures can be corrected. Protocol-based device-ID reading is not implemented or claimed. |
| `test-before-setup` | Code review and startup tests pass | Credentials/identity are validated before entity setup. Expected setup/authentication errors use HA exceptions and initial coordinator reads are awaited. Missing firmware/hardware values do not prevent setup. |
| `unique-config-entry` | Code review and duplicate tests pass | Checks include device ID, MAC and identities configured as children; duplicate tests assert aborted flows. |

The current inventory has **20 Bronze rules: 16 applicable rules and 4 justified exemptions**. Validator-backed evidence complements the code/document review; polling effectiveness and end-user discovery are not inferred from mocks.

## Automated enforcement

- Full suite: **409 tests**, with **94.23%** overall statement/branch coverage. The separately run library suite has **141 tests**.
- Config flow: complete statement/branch coverage. The dedicated config-flow gate is mandatory in CI.
- Overall coverage floor: 90%; strict mypy, pylint and inherited Ruff checks run through pre-commit.
- `scripts/check_quality_baseline.py` checks the Bronze inventory, exception reasons, metadata versions, icons, bundled translations, public documentation and local links. This checks artifacts, not behavioral compliance by itself.
- HACS Action and hassfest run without ignored checks. Successful baseline runs: [HACS/hassfest](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47351699873), [quality](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47351699400). Revalidate changed artifacts rather than treating those historical runs as validation of new work.

## Changes made by this audit

The initial README was a migration stub, and the imported Core page contained website-only Liquid includes and historic release/quality metadata. The public guides now provide complete standalone Markdown installation/removal instructions, brand description, model/features, operating behavior and limitations. The imported Core reference remains historical and is not required to configure the Marketplace package. No device communication or control behavior is changed by these documentation/tooling changes.

## Still outside this result

The owner confirmed installation through Marketplace from `main` at commit `f021190`; packaged translations/images and the pinned dependency were inspected. Candidate 0.1.0b2 has passed [quality](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47381412605) and [HACS/hassfest](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47381412602). On December 7, 2026, the owner confirmed physical-device tests and authorized stable release preparation/publication. No per-model/firmware test matrix was supplied. Candidate update/restart/removal and detailed [Zeroconf evidence](https://github.com/zentralySAU/zentraly-homeassistant/issues/2) are not inferred from that general confirmation. Release 0.1.0 is published and the catalog accepted Zentraly. Record the expanded release and its check results separately from the 0.1.0 evidence. See the [release checklist](releases.md). An isolated stable lab and successful configuration validation do not replace those checks. Higher-tier `done` entries are inherited; this audit does not certify Silver, Gold or Platinum.

## References

Individual rule requirements were read from the [official rule sources](https://github.com/home-assistant/developers.home-assistant/tree/master/docs/core/integration-quality-scale/rules). Custom packaging follows the [Marketplace integration guide](https://contributors.home-assistant.io/marketplace/guides/integrations/). Dependency provenance: [PyPI 0.4.1](https://pypi.org/project/zentraly/0.4.1/), [public source tag](https://github.com/zentralySAU/zentraly-python/tree/v0.4.1).
