---
name: macos-windows-input-toggle
description: Configure macOS Chinese/English input switching to behave more like Windows. Use when a Mac user wants Caps Lock to act as uppercase lock, left Shift tap to toggle Chinese/English, faster input switching, or Windows-style Chinese then Caps Lock then uppercase English then Caps Lock then Chinese behavior. Requires Karabiner-Elements for Shift/Caps remapping and macOS HID settings for Caps Lock delay removal.
---

# macOS Windows Input Toggle

## Purpose

Configure a Mac for Windows-like Chinese/English typing:

- Tap left Shift alone to toggle Chinese/English; hold left Shift remains Shift.
- Press Caps Lock from Chinese to enter uppercase ABC; press Caps Lock again to return to Chinese.
- Press Caps Lock in ABC lowercase to toggle uppercase/lowercase without returning to Chinese.
- Remove the macOS Caps Lock anti-mistouch delay.
- Preserve right Shift, existing input source hotkeys, and unrelated Karabiner rules.

This is not native macOS behavior. State clearly that Karabiner-Elements is required for left Shift and Windows-style Caps behavior.

## Safety Rules

- Ask for approval before installing Karabiner-Elements or changing live keyboard behavior.
- Never request or handle the user's macOS password. If installation needs admin authorization, open the GUI installer and let the user enter the password themselves.
- Backup `~/.config/karabiner/karabiner.json` before editing it.
- Merge into the selected Karabiner profile. Do not overwrite unrelated profiles, simple modifications, devices, or unrelated complex modification rules.
- Keep the changes scoped to two rule groups: left Shift and Caps Lock.
- If the user uses a non-Apple Chinese input method, inspect the active input source and adjust the Chinese input regex before applying.

## Workflow

1. Inspect the environment:

```bash
sw_vers
defaults read com.apple.HIToolbox AppleEnabledInputSources
test -d /Applications/Karabiner-Elements.app && echo installed || echo missing
```

2. If the user approves installation, install Karabiner-Elements. Prefer Homebrew:

```bash
brew install --cask karabiner-elements
```

If the cask installer fails because the terminal cannot read a sudo password, fetch and open the package instead:

```bash
brew fetch --cask karabiner-elements
open "$(brew --cache --cask karabiner-elements)"
```

Then let the user complete the GUI installer and grant Karabiner permissions in System Settings.

3. Apply the configuration with the bundled script:

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply --install-caps-delay
```

Use `--dry-run` first when the user wants a preview.

4. Verify:

```bash
jq -r '.profiles[] | select(.selected == true) | .complex_modifications.rules | length, .[].description' ~/.config/karabiner/karabiner.json
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --show-settings-window-guidance
hidutil property --get CapsLockDelayOverride
```

Karabiner should report no setup guidance, `driver_connected: true`, and no JSON parse error.

5. Ask the user to test:

- Chinese -> Caps Lock -> uppercase ABC -> Caps Lock -> Chinese.
- Chinese -> left Shift -> lowercase ABC -> left Shift -> Chinese.
- Chinese -> left Shift -> lowercase ABC -> Caps Lock -> uppercase ABC -> Caps Lock -> lowercase ABC.
- Hold left Shift + letter/symbol to confirm normal Shift behavior.

## Input Source Adaptation

The default script targets Apple's Simplified Chinese Pinyin input mode:

```text
com.apple.inputmethod.SCIM.ITABC
```

For other input methods, inspect:

```bash
defaults read com.apple.HIToolbox AppleSelectedInputSources
```

Then pass a regex:

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply \
  --chinese-input-mode-regex '^the\\.input\\.mode\\.id$'
```

For implementation details and troubleshooting, read `references/behavior-and-troubleshooting.md`.
