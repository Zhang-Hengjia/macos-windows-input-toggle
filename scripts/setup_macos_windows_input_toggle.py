#!/usr/bin/env python3
import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


OLD_RULE_DESCRIPTIONS = {
    "Tap left Shift alone to switch Chinese/English input source",
    "Caps Lock switches to ABC and toggles uppercase lock",
    "Caps Lock toggles between Chinese and uppercase ABC",
    "Windows-style Chinese/English toggle: tap left Shift",
    "Windows-style Chinese/English toggle: Caps Lock",
}


def run(cmd, check=True, capture=False):
    if capture:
        return subprocess.run(cmd, check=check, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return subprocess.run(cmd, check=check)


def karabiner_cli():
    path = Path("/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli")
    return str(path) if path.exists() else None


def ensure_karabiner_installed():
    if Path("/Applications/Karabiner-Elements.app").exists() and karabiner_cli():
        print("Karabiner-Elements is installed.")
        return

    brew = shutil.which("brew")
    if not brew:
        raise SystemExit("Karabiner-Elements is missing and Homebrew was not found. Install Karabiner manually, then rerun.")

    print("Installing Karabiner-Elements with Homebrew cask...")
    result = subprocess.run([brew, "install", "--cask", "karabiner-elements"], text=True)
    if result.returncode == 0:
        return

    print("Homebrew cask install did not complete, likely because sudo needs a GUI/admin prompt.")
    print("Fetching the cask and opening the installer for the user to approve...")
    run([brew, "fetch", "--cask", "karabiner-elements"], check=True)
    cache = run([brew, "--cache", "--cask", "karabiner-elements"], capture=True).stdout.strip()
    if cache:
        run(["open", cache], check=False)
    raise SystemExit("Finish the Karabiner GUI installer and permissions, then rerun this script with --apply.")


def default_karabiner_config():
    return {
        "profiles": [
            {
                "name": "Default profile",
                "selected": True,
                "complex_modifications": {
                    "parameters": {
                        "basic.to_if_alone_timeout_milliseconds": 250,
                        "basic.to_if_held_down_threshold_milliseconds": 250,
                    },
                    "rules": [],
                },
                "virtual_hid_keyboard": {"keyboard_type_v2": "ansi"},
            }
        ]
    }


def selected_profile(config):
    profiles = config.setdefault("profiles", [])
    if not profiles:
        profiles.append(default_karabiner_config()["profiles"][0])
    for profile in profiles:
        if profile.get("selected") is True:
            return profile
    profiles[0]["selected"] = True
    return profiles[0]


def left_shift_rule():
    return {
        "description": "Windows-style Chinese/English toggle: tap left Shift",
        "manipulators": [
            {
                "conditions": [
                    {"name": "windows_caps_mode", "type": "variable_if", "value": 1}
                ],
                "from": {
                    "key_code": "left_shift",
                    "modifiers": {"optional": ["caps_lock"]},
                },
                "to": [{"key_code": "left_shift", "lazy": True}],
                "to_if_alone": [
                    {"hold_down_milliseconds": 200, "key_code": "caps_lock"},
                    {"key_code": "vk_none"},
                    {"key_code": "spacebar", "modifiers": ["left_control"]},
                    {"set_variable": {"name": "windows_caps_mode", "value": 0}},
                ],
                "type": "basic",
            },
            {
                "from": {"key_code": "left_shift"},
                "to": [{"key_code": "left_shift", "lazy": True}],
                "to_if_alone": [
                    {"key_code": "spacebar", "modifiers": ["left_control"]},
                    {"set_variable": {"name": "windows_caps_mode", "value": 0}},
                ],
                "type": "basic",
            },
        ],
    }


def caps_lock_rule(chinese_input_mode_regex, abc_input_source_regex):
    return {
        "description": "Windows-style Chinese/English toggle: Caps Lock",
        "manipulators": [
            {
                "conditions": [
                    {"name": "windows_caps_mode", "type": "variable_if", "value": 1}
                ],
                "from": {
                    "key_code": "caps_lock",
                    "modifiers": {"optional": ["any"]},
                },
                "to_after_key_up": [
                    {"hold_down_milliseconds": 200, "key_code": "caps_lock"},
                    {"key_code": "vk_none"},
                    {"key_code": "spacebar", "modifiers": ["left_control"]},
                    {"set_variable": {"name": "windows_caps_mode", "value": 0}},
                ],
                "type": "basic",
            },
            {
                "conditions": [
                    {
                        "input_sources": [
                            {"input_mode_id": chinese_input_mode_regex}
                        ],
                        "type": "input_source_if",
                    }
                ],
                "from": {
                    "key_code": "caps_lock",
                    "modifiers": {"optional": ["any"]},
                },
                "to": [
                    {"select_input_source": {"input_source_id": abc_input_source_regex}},
                    {"set_variable": {"name": "windows_caps_mode", "value": 1}},
                ],
                "to_after_key_up": [
                    {"hold_down_milliseconds": 200, "key_code": "caps_lock"},
                    {"key_code": "vk_none"},
                ],
                "type": "basic",
            },
        ],
    }


def backup_file(path, backup_dir):
    if not path.exists():
        return None
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = backup_dir / f"{path.name}.{stamp}.bak"
    shutil.copy2(path, backup)
    return backup


def update_karabiner_config(args):
    config_path = Path.home() / ".config" / "karabiner" / "karabiner.json"
    backup_dir = Path(args.backup_dir).expanduser()
    if config_path.exists():
        config = json.loads(config_path.read_text())
    else:
        config = default_karabiner_config()

    profile = selected_profile(config)
    complex_mods = profile.setdefault("complex_modifications", {})
    parameters = complex_mods.setdefault("parameters", {})
    parameters.setdefault("basic.to_if_alone_timeout_milliseconds", 250)
    parameters.setdefault("basic.to_if_held_down_threshold_milliseconds", 250)
    rules = complex_mods.setdefault("rules", [])
    rules[:] = [r for r in rules if r.get("description") not in OLD_RULE_DESCRIPTIONS]
    rules.extend([
        left_shift_rule(),
        caps_lock_rule(args.chinese_input_mode_regex, args.abc_input_source_regex),
    ])

    text = json.dumps(config, indent=2, ensure_ascii=False) + "\n"
    if args.dry_run:
        print(text)
        return

    config_path.parent.mkdir(parents=True, exist_ok=True)
    backup = backup_file(config_path, backup_dir)
    if backup:
        print(f"Backed up Karabiner config to {backup}")
    config_path.write_text(text)
    print(f"Wrote {config_path}")

    cli = karabiner_cli()
    if cli:
        run([cli, "--set-variables", '{"windows_caps_mode":0}'], check=False)
        run([cli, "--select-profile", profile.get("name", "Default profile")], check=False)


def install_caps_delay_launch_agent(args):
    plist_path = Path.home() / "Library" / "LaunchAgents" / "local.user.capslock-delay-override.plist"
    backup_dir = Path(args.backup_dir).expanduser()
    payload = {
        "Label": "local.user.capslock-delay-override",
        "ProgramArguments": [
            "/usr/bin/hidutil",
            "property",
            "--set",
            '{"CapsLockDelayOverride":0}',
        ],
        "RunAtLoad": True,
    }

    if args.dry_run:
        print(plistlib.dumps(payload).decode())
        return

    backup = backup_file(plist_path, backup_dir)
    if backup:
        print(f"Backed up LaunchAgent to {backup}")
    plist_path.parent.mkdir(parents=True, exist_ok=True)
    plist_path.write_bytes(plistlib.dumps(payload))
    run(["hidutil", "property", "--set", '{"CapsLockDelayOverride":0}'], check=False)

    uid = str(os.getuid())
    run(["launchctl", "bootout", f"gui/{uid}", str(plist_path)], check=False)
    run(["launchctl", "bootstrap", f"gui/{uid}", str(plist_path)], check=False)
    run(["launchctl", "kickstart", "-k", f"gui/{uid}/local.user.capslock-delay-override"], check=False)
    print(f"Installed CapsLockDelayOverride LaunchAgent at {plist_path}")


def main():
    parser = argparse.ArgumentParser(description="Configure Windows-style macOS Chinese/English input switching.")
    parser.add_argument("--apply", action="store_true", help="Write changes. Without this, the script prints planned JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Print generated config/plist without writing.")
    parser.add_argument("--install-karabiner", action="store_true", help="Install or open the Karabiner-Elements installer if missing.")
    parser.add_argument("--install-caps-delay", action="store_true", help="Apply and persist CapsLockDelayOverride=0.")
    parser.add_argument("--chinese-input-mode-regex", default="^com\\.apple\\.inputmethod\\.SCIM\\.ITABC$", help="Karabiner regex for the Chinese input_mode_id.")
    parser.add_argument("--abc-input-source-regex", default="^com\\.apple\\.keylayout\\.ABC$", help="Karabiner regex for the ABC input_source_id.")
    parser.add_argument("--backup-dir", default="~/.config/karabiner/backups", help="Backup directory.")
    args = parser.parse_args()

    if not args.apply and not args.dry_run:
        args.dry_run = True

    if args.install_karabiner and not args.dry_run:
        ensure_karabiner_installed()

    update_karabiner_config(args)

    if args.install_caps_delay:
        install_caps_delay_launch_agent(args)

    print("Next: open Karabiner-Elements and grant Accessibility, Input Monitoring, and VirtualHIDDevice permissions if prompted.")


if __name__ == "__main__":
    try:
        main()
    except json.JSONDecodeError as exc:
        raise SystemExit(f"Karabiner JSON parse error: {exc}") from exc
