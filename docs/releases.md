# Releases and catalog submission

## Release history

- [Zentraly 0.1.0](https://github.com/zentralySAU/zentraly-homeassistant/releases/tag/0.1.0) was the first stable Marketplace release. It supports 16 models and uses `zentraly==0.4.1`.
- [Catalog submission #15866](https://github.com/hacs/default/pull/15866) was merged on December 14, 2026. Users can find Zentraly through Marketplace search.
- [Zentraly 0.2.0](release-notes/0.2.0.md) supports [32 models](devices.md#models) across ten platforms and uses `zentraly==0.5.0`.

## Validate an update

1. Run tests, the coverage gates, pre-commit, hassfest and the HACS Action. Review the change against the [internal Bronze audit](bronze-audit.md).
2. Test the affected models and verify installation, reload and updates in an isolated stable HA profile. Record manual test results independently from automated coverage.
3. When the update needs a new library release, publish and verify that dependency before releasing the integration that pins it. Verify the installed package in a clean environment.
4. Keep the integration version, tag and release notes aligned. Include supported models, minimum HA version and any actions users must take.

## Package and version policy

Marketplace installs `custom_components/zentraly` directly from the repository release. Everything needed at runtime is inside that directory; the separate Python dependency is installed by HA. No generated release ZIP or extra build step is currently required, and `zip_release` is not enabled.

The release tag and manifest version must match. Keep `pyproject.toml` and `uv.lock` aligned too. Release notes should put required user actions first, describe actual changes and identify the minimum supported HA version. Update `hacs.json` when increasing that minimum. Do not claim tests on HA versions or hardware that were not tested.

Prereleases are for users who explicitly enable them. Stable publication makes a release available by repository URL; it does not by itself add Zentraly to catalog search. Catalog installation and updates do not require GitHub authentication, while custom-repository access does.

## Catalog updates

The existing catalog listing follows published releases. The catalog and Marketplace refresh independently, so a release can take several hours to appear in the interface. Confirm availability from a clean Marketplace profile after publishing. See the [Marketplace release guide](https://contributors.home-assistant.io/marketplace/guides/releases/#how-a-release-reaches-users).

## Update and recovery

Before an update, users should read the release notes and back up HA. Updates arrive through Marketplace and HA's update interface; visibility is not immediate. Users can choose a previous published version from the repository menu. Package rollback does not reverse configuration migrations, so document when a backup restore is needed. Never require deleting working entries merely to update.

The initial stable release does not claim verified migration from an old Core development checkout. A development copy and the custom component must not run simultaneously against the same physical devices.

## Official references

- [Publish a custom integration](https://contributors.home-assistant.io/marketplace/guides/integrations/)
- [Releases and updates](https://contributors.home-assistant.io/marketplace/guides/releases/)
- [Catalog submission](https://contributors.home-assistant.io/marketplace/guides/catalog/)
- [Validation checks](https://contributors.home-assistant.io/marketplace/reference/validation/)
- [Marketplace and GitHub](https://www.home-assistant.io/integrations/marketplace/#connecting-github)
