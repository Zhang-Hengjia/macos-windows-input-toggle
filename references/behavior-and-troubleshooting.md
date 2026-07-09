# Behavior And Troubleshooting

## Intended Behavior

This setup combines native macOS input switching, a HID Caps Lock delay override, and Karabiner-Elements complex modifications.

Target behavior:

| Starting state | Key | Result |
| --- | --- | --- |
| Chinese | left Shift tap | ABC lowercase |
| ABC lowercase | left Shift tap | Chinese |
| Chinese | Caps Lock | ABC uppercase |
| ABC uppercase entered from Chinese by Caps Lock | Caps Lock | Chinese |
| ABC lowercase | Caps Lock | ABC uppercase |
| ABC uppercase entered from ABC lowercase by Caps Lock | Caps Lock | ABC lowercase |

## Important Limits

- macOS does not natively support "tap left Shift to toggle input source" like Windows. Karabiner-Elements is required.
- Karabiner cannot truly force a global "Caps Lock on" state independently of macOS; it emulates the workflow by sending Caps Lock with `hold_down_milliseconds` and tracking a variable.
- The variable `windows_caps_mode` records only one fact: uppercase ABC was entered from Chinese using Caps Lock. If the user changes input sources through the menu, Spotlight, another tool, or system shortcuts, the variable can desync. Reset with:

```bash
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --set-variables '{"windows_caps_mode":0}'
```

## Why The Rules Are Split

Karabiner must delay the actual Caps Lock event until after the physical key is released. Sending `select_input_source` and `caps_lock` on the same key-down can leave the first press in ABC lowercase.

Use this pattern:

- `to`: select ABC and set `windows_caps_mode`.
- `to_after_key_up`: send `{ "key_code": "caps_lock", "hold_down_milliseconds": 200 }`, then `vk_none`.

Use an input-source condition so Caps Lock only enters `windows_caps_mode` from Chinese. In ABC lowercase, Caps Lock should fall through to native uppercase/lowercase behavior.

## Permission Checks

Karabiner requires:

- Accessibility permission.
- Input Monitoring permission.
- Karabiner DriverKit VirtualHIDDevice system extension approval.

Useful checks:

```bash
systemextensionsctl list | rg -i 'pqrs|karabiner|virtual'
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --show-settings-window-guidance
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --list-connected-devices
```

Expected guidance state after authorization:

```text
"current_setup": "none"
"driver_connected": true
"virtual_hid_keyboard_ready": true
"karabiner_json_parse_error_message": ""
```

## Caps Lock Delay Override

Apply immediately:

```bash
hidutil property --set '{"CapsLockDelayOverride":0}'
```

Persist at login with a LaunchAgent running:

```bash
/usr/bin/hidutil property --set '{"CapsLockDelayOverride":0}'
```

Do not put this in `~/.zshrc`; that only runs when a shell opens and repeats for every terminal session.
