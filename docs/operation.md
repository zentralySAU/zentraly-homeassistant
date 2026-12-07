# Operation and troubleshooting

## Data updates

Zentraly receives state reports over a local WebSocket connection. Reports update the fields they contain without clearing unrelated fields.

For eleven models, a Home Assistant coordinator reads entity state every five minutes as a synchronization fallback. Each physical device has an independent coordinator, and its channels retain separate state. Partial reports do not postpone these reads. Periodic state reads are disabled for ZTTZB, ZTAAI, ZTHZB, ZTHG2, and ZTAAK. Home Assistant manages polling and respects the integration entry's setting to disable polling. Initial reads, reads after reconnection, explicit reads, reads following actions, writes, reports, and the gateway connection keepalive remain available. Each child uses its own model's policy, independently of its parent. ZTBIN RSSI is updated only through reports.

A parent and its children share a connection. Updates are routed to the corresponding device and endpoint, including each ZTIKD channel. If the parent connection is lost, its devices become unavailable while the integration reconnects. A child that stops responding can become unavailable without affecting a responding sibling or parent.

The integration waits for the network connection and reads initial state before loading entities. A failed individual reading retains its previous value while independent readings finish; an explicit unavailable value clears the corresponding field. A confirmed MAC identity mismatch stops setup instead of retrying against an unexpected device. Rediscovery of the original device at a changed address can recover that entry.

Firmware and hardware versions are read when a device loads and after reconnection. Each supported device, including child devices and gateways, provides a diagnostic **Refresh device information** button to read these versions manually. There is no periodic version check. An incomplete manual reading identifies whether firmware, hardware, or both could not be read, preserves known values, and saves any version received. Failed automatic readings do not prevent device setup or reconnection. The **Home Assistant Core Integration: Update entity** action refreshes entity state, not versions. Discovery of a changed IP address or port reloads the configured connection.

For models that support both direct and child connections, the Wi-Fi signal entity is created only for a direct connection. When the device is configured as a child, the integration removes any existing Wi-Fi signal entity for that child and does not send Wi-Fi signal reads. Electrical power and other supported radio measurements remain available.

## Troubleshooting

- **Repository not found in Marketplace:** Until catalog admission, add it by the repository URL in the [installation guide](installation.md#install-through-marketplace). Select the stable release; prereleases are only needed for designated test candidates.
- **UNDEFINED deprecation warning:** Stable release 0.1.0 includes the replacement for the deprecated alias. Confirm the installed version and restart HA after updating; copying files into the installed component is not part of the update procedure.
- **Network device not discovered:** Check that third-party connections are enabled, the device is reachable, and Home Assistant and the device are on the same local network.
- **No parent listed:** Configure a ZTTIN or supported gateway first, check that its entry is loaded, and confirm that it supports the child. ZTTIN has a one-child limit; the three gateways have no child-count limit imposed by the integration.
- **Child cannot be added:** Check the child device ID and full MAC address and that it responds through the selected parent. Duplicate devices and unsupported parent-child combinations are rejected.
- **Invalid password:** Use the password from the device's **About device** section, not your Zentraly account password.
- **Display controls unavailable:** Enable **Always-on display** on ZTTIN, ZTTWZ, or ZTMWZ.
- **OpenTherm entities unavailable:** Check the device's reported output type and OpenTherm connection.
- **Connection busy:** Wait and retry the action. This message does not by itself mean the device is offline.


## Actions and automations

The integration registers no custom `zentraly.*` service actions, triggers or conditions. Use standard HA entity actions, such as `climate.set_temperature`, `climate.set_hvac_mode`, `climate.set_preset_mode`, `switch.turn_on`, `number.set_value`, `select.select_option` and `button.press`, on entities that support them. Availability and allowed values depend on the device.

Entity reset buttons send commands to the device; the diagnostic information button only refreshes metadata. Press reset buttons deliberately. A configuration entity writes the device parameter and does not add independent control/recovery logic in HA.

For example, set a thermostat to 18 °C at 22:00 with a time trigger and the standard climate action. This selects manual mode. If HA displays Fahrenheit, use the equivalent value in the instance's configured units; the integration sends Celsius in device-supported half-degree steps.

```yaml
alias: Set Zentraly temperature at night
triggers:
  - trigger: time
    at: "22:00:00"
actions:
  - action: climate.set_temperature
    target:
      entity_id: climate.example
    data:
      temperature: 18
```

This example assumes a Celsius HA instance. Replace the example entity ID with your thermostat.

## Known limitations

- Discovery of a not-yet-installed custom integration is not guaranteed. mDNS visibility depends on network configuration; manual IPv4 setup is available.
- Manual setup/reconfiguration accepts IPv4 addresses only and uses port 80.
- Passwords are exactly six ASCII alphanumeric characters and are normalized to uppercase.
- The device ID's full format is not fixed. The integration checks supported model and duplicates, but a device-ID read command is not implemented.
- HA uses the device's schedule in automatic mode; schedule editing is not supported.
- A parent connection is shared by its children. Losing it affects their availability; a nonresponding child can be isolated from its responding siblings.
- Child discovery, child area creation and dialogs are not equivalent to HA's native parent setup. Only supported parent-child combinations are allowed.
- There are no periodic firmware/hardware version reads, and the integration does not update device firmware.
- Automated tests do not establish physical compatibility by themselves. The owner confirmed physical testing on December 7, 2026; no per-model/firmware test matrix was supplied. Installer lifecycle and detailed discovery evidence remain separately tracked.

## Report a problem

Use the repository issue tracker and include HA/integration/library versions, model, direct/child role, expected and actual behavior, and whether a reconnect or retry changes the result. Remove passwords and personal device/network identifiers from shared logs. For missing discovery, also report whether manual IPv4 setup works and whether HA/device are on the same subnet.
