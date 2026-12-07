# Installation and removal

## Requirements

- Home Assistant 2026.12.0 or newer. Automated compatibility is measured against 2026.12.0; physical-device results are tracked separately.
- A supported [Zentraly model](devices.md), powered and provisioned through the Zentraly app from the Google Play Store or Apple App Store.
- A direct-network device connected to the local network and reachable from the HA host. For a child, configure and reach its supported parent first.
- Third-party connections enabled in the device's advanced settings in the Zentraly app.
- The device ID and device password from **About device** in that app. The password is not the Zentraly account password.
- Network access from HA to the parent's local WebSocket service on TCP port 80. Discovery uses mDNS; multicast visibility depends on the network. Manual setup supports IPv4 only.
- Internet access during installation to download the integration and its pinned PyPI dependency. Normal device communication is local.

Do not load a development Core copy and this custom component with the same `zentraly` domain in the same HA installation. Back up an existing installation before changing distributions. Automatic migration from the old Core development environment has not been physically verified.

## Install through Marketplace

Install stable release **0.1.0**. Prereleases do not need to be enabled.

1. Open **Settings > Marketplace** as an administrator and accept its initial notice if prompted.
2. Add `https://github.com/zentralySAU/zentraly-homeassistant` as a custom repository with category **Integration**. Until catalog admission, Zentraly may not appear in ordinary catalog search.
3. Open the repository and install the approved version. Enable prereleases only when testing a designated candidate.
4. Restart HA if it requests it. A first config-flow installation normally loads without a restart; updates of loaded integrations can require one.
5. Open **Settings > Devices & services > Add integration**, choose **Zentraly**, and follow one of the paths below.

### GitHub connection and catalog status

Until Zentraly is included in the shared catalog, adding this custom repository requires connecting GitHub to Marketplace. Its device sign-in code authorizes that connection; it is not device authentication or approval of Zentraly. Never enter your Zentraly device password into GitHub.

After catalog inclusion, browsing, installing and updating catalog content do not require a GitHub connection. Marketplace automatically recognizes an already installed custom repository when it becomes a catalog entry; reinstallation is not required. See [Marketplace's GitHub connection documentation](https://www.home-assistant.io/integrations/marketplace/#connecting-github).

### Select the intended version

Select the stable release **0.1.0** and confirm the installed version on the repository page. Use a designated prerelease only when testing a future candidate; the default branch is not a substitute for a release.

Repository publication and catalog admission are separate: a published stable release can be installed by URL while catalog review is pending.

## Add a discovered device

After the integration is installed, check **Settings > Devices & services > Discovered**. If a supported device appears, select **Configure**, enter the device password and submit. The integration verifies connectivity and authentication before creating an entry. Discovery before installation must not be assumed.

The password must contain exactly six ASCII letters/digits, without symbols. Letters are converted to uppercase before authentication and saving.

## Add a device by IP address

1. Add **Zentraly** and choose **Add a device by IP address**.
2. Enter the device's IPv4 address, device ID including its model prefix, and six-character device password.
3. Submit the form. The integration connects on port 80, checks authentication and reads the MAC address.
4. Complete HA's device naming/area dialog if offered.

Hostnames, URLs and IPv6 addresses are not supported by this form. Only supported direct-network models can be added this way. An already configured device ID or MAC is rejected; a pending discovery does not block manual setup. Reading the device ID through a protocol command is a pending improvement, so successful MAC/password validation must not be described as command-based ID verification.

## Add a child

[Supported parent/child combinations](devices.md#parent-and-child-combinations) are model-specific. Pair the child with its physical parent using the manufacturer's procedure first; HA setup does not replace that pairing.

1. Configure the parent and make sure its entry is loaded.
2. Add **Zentraly**. If HA asks, choose **Configure another instance of Zentraly**.
3. Choose **Add a child device**, then select an available parent. Only compatible loaded parents with capacity are offered.
4. Enter the child's device ID and MAC address, not the parent's MAC.
5. Submit. The integration validates the child through the parent and creates a subentry of the existing parent entry.
6. Optionally change its name and area, then select **Finish**. Closing the optional form keeps the added child and discards unsaved name/area edits.

The child MAC may have 12 or 16 hexadecimal digits; keep all digits. Colons or hyphens are accepted. Children share the parent's network connection and do not need a separate IP address or password. The parent entry's **Add device** action, where available, follows the same validation.

The child area selector currently lists existing areas. Create a new area through **Settings > Areas, labels & zones** first if needed. Its dialog differs from HA's native parent naming dialog.

## Change a device IP address

Open the parent/direct-device entry's menu in **Settings > Devices & services > Zentraly** and choose **Reconfigure**. Enter the new IPv4 address. The integration uses the existing password and fixed port 80, checks the stored MAC, then saves and reloads only on success.

Device/entry/entity identities, children, names and areas are retained. Wrong MAC, invalid address, rejected credentials or a failed connection leave the previous configuration unchanged. Matching Zeroconf announcements can subsequently update the connection address too. Children have no separate address settings.

## Update a password

If the device rejects stored credentials, HA requests reauthentication. Enter its current six-character password from the Zentraly app. The integration normalizes it to uppercase and preserves the parent entry and child configuration on recovery.

## Update the integration

Install a published update through Marketplace, read its release notes and restart when requested. Integration release versions and the pinned library dependency are maintained separately. Back up HA before installing a test release or making a distribution change. Published updates appear through Marketplace and HA's update interface; they may not appear immediately. Custom repositories use a GitHub connection to check for updates. See the [official update behavior](https://contributors.home-assistant.io/marketplace/guides/releases/#how-a-release-reaches-users).

To return to an earlier release, use the repository menu to select an available previous version and restart when requested. A package downgrade does not undo configuration migrations: restore a compatible backup if its release notes require one. Do not delete working entries just to update the integration.

## Remove a child or parent

To remove a child independently, open its parent entry in **Settings > Devices & services > Zentraly** and remove that child's subentry. To remove a parent, open its entry menu, choose **Delete** and confirm. Deleting the parent entry removes its configured child subentries from HA too.

These operations do not factory-reset or physically unpair the devices. Unpairing, if wanted, is a separate action in the manufacturer's system.

## Remove the integration package

1. Delete the Zentraly entries from **Settings > Devices & services**.
2. Open Zentraly in Marketplace and remove/uninstall its repository package.
3. Restart HA if requested.

No manual edits to HA's `.storage` files are required. For an old manually copied custom component, stop HA before removing its `custom_components/zentraly` directory; do not confuse that with uninstalling through Marketplace.
