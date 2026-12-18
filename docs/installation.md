# Installation and removal

## Requirements

- Home Assistant 2026.12.0 or newer. Automated compatibility is measured against 2026.12.0; physical-device results are tracked separately.
- A supported [Zentraly model](devices.md) that's powered on and already set up in the Zentraly app.
- The device and Home Assistant on the same local network. For a child device, its parent connects to that network and must be configured in Home Assistant first.
- The device ID and device password shown under **Device information** in the Zentraly app.
- Network access from HA to the parent's local WebSocket service on TCP port 80. Discovery uses mDNS; multicast visibility depends on the network. Manual setup supports IPv4 only.
- Internet access during installation to download the integration and its pinned PyPI dependency. Normal device communication is local.

Do not load a development Core copy and this custom component with the same `zentraly` domain in the same HA installation. Back up an existing installation before changing distributions. Automatic migration from the old Core development environment has not been physically verified.

## Install through Marketplace

1. Open **Settings > Marketplace** as an administrator.
2. Search for **Zentraly**, open its listing, and install the stable release.
3. Restart Home Assistant if prompted.
4. Open **Settings > Devices & services** to add a device through one of the paths below.

Zentraly is listed in the shared catalog. Catalog installation works without connecting a GitHub account. You can also [open Zentraly directly in Marketplace](https://my.home-assistant.io/redirect/marketplace_repository/?owner=zentralySAU&repository=zentraly-homeassistant&category=integration). For models and features by version, see the [published releases](https://github.com/zentralySAU/zentraly-homeassistant/releases).

## Add a discovered device

After the integration is installed, check **Settings > Devices & services > Discovered**. If a supported device appears, select **Configure**, enter the device password and submit. Discovery shows the commercial model alongside the device ID. Zentraly verifies connectivity and authentication before creating an entry. If a form rejects your input, correct the highlighted field and submit again. The values you entered stay in the form, and the password field remains masked.

The password must contain exactly six ASCII letters/digits, without symbols. Letters are converted to uppercase before authentication and saving.

## Add a device by IP address

1. Add **Zentraly** and choose **Add a device by IP address**.
2. Enter the device's IPv4 address, device ID including its model prefix, and six-character device password.
3. Submit the form. The integration connects on port 80, checks authentication and reads the MAC address.
4. Complete HA's device naming/area dialog if offered.

Hostnames, URLs and IPv6 addresses are not supported by this form. Use this method when the device was set up directly on the network in the Zentraly app. If a dual-role model was paired with a gateway in the app, add it as a child of that gateway in Home Assistant. An already configured device ID or MAC is rejected; a pending discovery does not block manual setup. Reading the device ID through a protocol command is a pending improvement, so successful MAC/password validation must not be described as command-based ID verification.

## Add a child

[Supported parent/child combinations](devices.md#parent-and-child-combinations) are model-specific. Pair the child with its physical parent using the manufacturer's procedure first; HA setup does not replace that pairing.

1. Configure the parent and make sure its entry is loaded.
2. Add **Zentraly**. If HA asks, choose **Configure another instance of Zentraly**.
3. Choose **Add a child device**, then select an available parent. Only compatible loaded parents with capacity are offered.
4. Enter the child's device ID and MAC address, not the parent's MAC.
5. Submit. The integration validates the identity and creates a subentry under the parent. ZT children must answer a read through the parent. OE sensors accept no reads, so their state appears after the first report.
6. Optionally change its name and area, then select **Finish**. Closing the optional form keeps the added child and discards unsaved name/area edits.

The child MAC may have 12 or 16 hexadecimal digits; keep all digits. Colons or hyphens are accepted. Children share the parent's network connection and do not need a separate IP address or password. The parent entry's **Add device** action, where available, follows the same validation.

If validation fails, the form keeps the device ID and MAC so you can correct them. This applies to both the Zentraly setup menu and the parent entry’s **Add device** action. The child area selector lists existing areas. Create a new area through **Settings > Areas, labels & zones** first if needed. Its dialog differs from HA's native parent naming dialog.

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
