# Releases and catalog submission

## Current status

Release preparation updated on December 7, 2026. Stable publication follows final validation; catalog submission remains a separate step.

| Area | Status |
| --- | --- |
| Supported baseline | Home Assistant 2026.12.0, Python 3.14.2 or newer |
| Library | Published `zentraly==0.4.1`; versioned independently |
| Current candidate | [0.1.0b2](https://github.com/zentralySAU/zentraly-homeassistant/releases/tag/0.1.0b2), commit `9d826f3` |
| Candidate CI | [Quality](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47381412605) and [HACS/hassfest](https://github.com/zentralySAU/zentraly-homeassistant/actions/runs/47381412602) passed |
| Installation | Owner confirmed Marketplace installation of `main` at `f021190`; candidate update/restart/removal are pending |
| Physical validation | Owner confirmed physical testing on December 7, 2026; no model/firmware matrix supplied. Tracked in [issue #1](https://github.com/zentralySAU/zentraly-homeassistant/issues/1) and [issue #2](https://github.com/zentralySAU/zentraly-homeassistant/issues/2) |
| First stable release | **0.1.0**, prepared for publication after final CI |
| Catalog | Not submitted; this is an independent integration, not a replacement for a shipped Core integration |

The integration currently supports [16 models and seven entity platforms](devices.md). Refer to [installation](installation.md), [operation and limitations](operation.md), and the [internal Bronze audit](bronze-audit.md). Bronze is an internal baseline, not an official certification.

## Before publishing 0.1.0

The checked items below record preparation already verified, not approval to publish. Recheck release-sensitive requirements on the final commit.

- [x] Public repository with description, topics, issues enabled and an Apache-2.0 license.
- [x] Integration under `custom_components/zentraly`, with English/Spanish translations and local brand images.
- [x] Manifest includes domain, owner, documentation, issue tracker, version and pinned library requirement.
- [x] `hacs.json` names Zentraly and requires HA 2026.12.0.
- [x] Public documentation covers models, setup paths, updates/removal, limitations and support.
- [x] HACS validation and hassfest workflows run without ignored checks.
- [x] Full candidate test suite passes: 391 tests, 93.35% total coverage and complete config-flow statement/branch coverage.
- [x] [Stable release notes](release-notes/0.1.0.md) are prepared.
- [ ] Install/update the intended candidate through Marketplace; verify version, dependency, translations and images.
- [ ] Verify restart and removal using a disposable setup where removal would otherwise lose real devices.
- [x] Owner confirms physical-device tests and authorizes proceeding with stable publication (December 7, 2026). No detailed per-model/firmware matrix or individual scenario results were supplied.
- [ ] Review and merge the prepared documentation, tooling and integration changes into `main`, preserving pushed history. The default branch currently predates the candidates.
- [x] Set manifest and project versions to `0.1.0`, regenerate `uv.lock`, and replace candidate-only README/install instructions with stable instructions. Review actual changes since the validated candidate.
- [ ] Run checks on that exact final commit: tests/coverage, config-flow gate, artifact/link gate, pre-commit, HACS and hassfest. Record final CI URLs; candidate CI does not validate later changes.
- [ ] Confirm the tag `0.1.0` is unused and select the reviewed final commit explicitly.
- [x] Owner authorizes proceeding with item 7 and physical tests are confirmed. Release notes retain limits on the available physical evidence.
- [ ] Publish a regular GitHub Release named `0.1.0` at that commit, with the matching tag and reviewed notes. A tag alone is insufficient. This must not be marked as a prerelease.
- [ ] Verify the published source contains the matching manifest version and packaged files, then verify Marketplace offers and installs the stable release.

Do not create the stable tag ahead of the reviewed final commit. Keep existing candidate releases/tags intact. No library release is required unless library code changes.

## Package and version policy

Marketplace installs `custom_components/zentraly` directly from the repository release. Everything needed at runtime is inside that directory; the separate Python dependency is installed by HA. No generated release ZIP or extra build step is currently required, and `zip_release` is not enabled.

The release tag and manifest version must match. Keep `pyproject.toml` and `uv.lock` aligned too. Release notes should put required user actions first, describe actual changes and identify the minimum supported HA version. Update `hacs.json` when increasing that minimum. Do not claim tests on HA versions or hardware that were not tested.

Prereleases are for users who explicitly enable them. Stable publication makes a release available by repository URL; it does not by itself add Zentraly to catalog search. Catalog installation and updates do not require GitHub authentication, while custom-repository access does.

## Catalog submission after stable publication

The shared catalog is maintained in `hacs/default`. Its review is separate from this repository's CI and release publication.

1. Recheck the current catalog requirements and PR template. Confirm Zentraly is not already listed, the repository remains public/unarchived and ownership is correct.
2. Confirm a full stable GitHub Release exists, and collect its URL plus passing HACS/hassfest run URLs for the submitted release. Retain the quality evidence too.
3. Fork `hacs/default` and create a submission branch from its current `master`. Add only `zentralySAU/zentraly-homeassistant` to the `integration` JSON list in alphabetical order. Validate the JSON and sorting.
4. Prepare the full upstream PR template without deleting unchecked boxes. Include the stable release, HACS and hassfest URLs and only statements verified to be true. The owner reviews the concrete diff and description before submission.
5. Submit from the owner's personal contributor account with maintainer edits allowed, as required by the catalog guide. If repository ownership moves to an organization, recheck which account must submit; do not assume an organization can author the PR.
6. Address review feedback and re-run affected checks. Follow the guide's instruction not to request individual reviewers. Review timing has no guaranteed deadline; users can install by URL meanwhile.
7. After acceptance, verify catalog discovery and normal installation/update. Marketplace automatically recognizes an already installed custom repository when it enters the catalog.

No catalog fork, upstream PR or reviewer message is created by this preparation. Tracking item 8 remains open until submission and admission are complete.

## Update and recovery

Before an update, users should read the release notes and back up HA. Updates arrive through Marketplace and HA's update interface; visibility is not immediate. Users can choose a previous published version from the repository menu. Package rollback does not reverse configuration migrations, so document when a backup restore is needed. Never require deleting working entries merely to update.

The initial stable release does not claim verified migration from an old Core development checkout. A development copy and the custom component must not run simultaneously against the same physical devices.

## Official references

- [Publish a custom integration](https://contributors.home-assistant.io/marketplace/guides/integrations/)
- [Releases and updates](https://contributors.home-assistant.io/marketplace/guides/releases/)
- [Catalog submission](https://contributors.home-assistant.io/marketplace/guides/catalog/)
- [Validation checks](https://contributors.home-assistant.io/marketplace/reference/validation/)
- [Marketplace and GitHub](https://www.home-assistant.io/integrations/marketplace/#connecting-github)
