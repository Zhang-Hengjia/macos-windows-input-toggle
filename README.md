# macOS Windows Input Toggle

## 中文说明

让 macOS 的中英文输入切换更接近 Windows 习惯，适合主要进行论文写作、PPT 制作、文档编辑等高频中英文混输工作的用户。

本项目提供一个 Codex Skill 和自动配置脚本，用于配置：

- `Caps Lock`：保留大小写锁定功能。
- 中文状态按 `Caps Lock`：直接进入英文大写。
- 由中文进入的英文大写状态再按 `Caps Lock`：回到中文。
- 中文状态短按左 `Shift`：切换到英文小写。
- 英文小写状态短按左 `Shift`：切回中文。
- 英文小写状态按 `Caps Lock`：切换到英文大写。
- 由英文小写进入的英文大写状态再按 `Caps Lock`：回到英文小写，而不是回中文。
- 去除 macOS 对 `Caps Lock` 的防误触延迟。

### 为什么需要这个项目

macOS 原生不支持“短按左 Shift 切换中英文”的 Windows 式输入习惯。中文输入法下的 `Caps Lock` 行为也不同于 Windows，经常会进入输入法内部的英文小写模式，而不是直接进入英文大写。

本项目通过 Karabiner-Elements 和 macOS HID 设置实现更符合 Windows 使用习惯的输入体验。

### 前提条件

- macOS。
- Homebrew，推荐用于安装 GitHub CLI 或 Karabiner-Elements。
- Karabiner-Elements，用于左 Shift 和 Caps Lock 的键盘行为重映射。
- 默认适配 Apple 简体拼音输入法：`com.apple.inputmethod.SCIM.ITABC`。

如果你使用搜狗输入法、鼠须管、微信输入法等第三方中文输入法，需要先查看对应的 input source，再调整脚本参数。

### 快速使用

克隆仓库后执行：

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply --install-caps-delay
```

如果尚未安装 Karabiner-Elements，可执行：

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply --install-karabiner --install-caps-delay
```

如果系统要求授权，请在系统设置中允许 Karabiner-Elements 的：

- 辅助功能权限；
- 输入监控权限；
- Karabiner DriverKit VirtualHIDDevice 系统扩展。

### 预览配置

如果只想查看将要写入的配置，不修改系统：

```bash
python3 scripts/setup_macos_windows_input_toggle.py --dry-run
```

### 验证

执行：

```bash
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --show-settings-window-guidance
hidutil property --get CapsLockDelayOverride
```

理想状态下，Karabiner 应显示：

```text
"current_setup": "none"
"driver_connected": true
"virtual_hid_keyboard_ready": true
```

`CapsLockDelayOverride` 应返回 `0`。

### 推荐测试顺序

1. 中文输入状态下按 `Caps Lock`，应进入英文大写；再按 `Caps Lock`，应回到中文。
2. 中文输入状态下短按左 `Shift`，应进入英文小写；再短按左 `Shift`，应回到中文。
3. 中文输入状态下短按左 `Shift` 进入英文小写，再按 `Caps Lock` 进入英文大写，再按 `Caps Lock` 应回到英文小写。
4. 按住左 `Shift` 输入字母或符号，确认仍是正常上档键。

### 注意事项

- 本项目不会让 macOS 原生支持 Windows 输入法逻辑，而是通过 Karabiner-Elements 模拟该行为。
- 脚本会备份已有 Karabiner 配置，并尽量合并到当前选中的 profile。
- 脚本只管理两组规则：左 Shift 和 Caps Lock。其他 Karabiner 规则会保留。
- 如果你通过输入法菜单、其他快捷键或第三方工具切换输入源，内部状态变量可能短暂不同步。可用以下命令重置：

```bash
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --set-variables '{"windows_caps_mode":0}'
```

### 作为 Codex Skill 使用

本仓库本身也是一个 Codex Skill。可以复制到：

```bash
~/.codex/skills/macos-windows-input-toggle
```

然后在 Codex 中使用：

```text
Use $macos-windows-input-toggle to configure my Mac for Windows-style Chinese/English and Caps Lock behavior.
```

## English

Make macOS Chinese/English input switching feel closer to Windows. This is useful for users who frequently write papers, prepare slides, edit documents, and switch between Chinese and English text.

This repository provides a Codex Skill and an automation script that configure:

- `Caps Lock`: keeps its uppercase-lock purpose.
- Press `Caps Lock` while in Chinese: switch directly to uppercase ABC.
- Press `Caps Lock` again after entering uppercase ABC from Chinese: return to Chinese.
- Tap left `Shift` while in Chinese: switch to lowercase ABC.
- Tap left `Shift` while in lowercase ABC: return to Chinese.
- Press `Caps Lock` while in lowercase ABC: switch to uppercase ABC.
- Press `Caps Lock` again after entering uppercase ABC from lowercase ABC: return to lowercase ABC, not Chinese.
- Remove macOS Caps Lock anti-mistouch delay.

### Why This Exists

macOS does not natively support the Windows-style “tap left Shift to toggle Chinese/English” behavior. In Chinese input methods, `Caps Lock` can also enter an input-method-level lowercase English mode instead of direct uppercase English.

This project uses Karabiner-Elements and macOS HID settings to approximate the Windows typing workflow.

### Requirements

- macOS.
- Homebrew, recommended for installing GitHub CLI or Karabiner-Elements.
- Karabiner-Elements for left Shift and Caps Lock remapping.
- Apple Simplified Chinese Pinyin is supported by default: `com.apple.inputmethod.SCIM.ITABC`.

For third-party Chinese input methods such as Sogou, Rime, or WeChat Input, inspect the input source first and pass a custom regex to the script.

### Quick Start

After cloning the repository, run:

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply --install-caps-delay
```

If Karabiner-Elements is not installed:

```bash
python3 scripts/setup_macos_windows_input_toggle.py --apply --install-karabiner --install-caps-delay
```

If macOS asks for permissions, allow Karabiner-Elements in System Settings for:

- Accessibility;
- Input Monitoring;
- Karabiner DriverKit VirtualHIDDevice system extension.

### Preview

To preview the generated configuration without changing the system:

```bash
python3 scripts/setup_macos_windows_input_toggle.py --dry-run
```

### Verification

Run:

```bash
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --show-settings-window-guidance
hidutil property --get CapsLockDelayOverride
```

Karabiner should report:

```text
"current_setup": "none"
"driver_connected": true
"virtual_hid_keyboard_ready": true
```

`CapsLockDelayOverride` should return `0`.

### Recommended Tests

1. Chinese input, press `Caps Lock`: should enter uppercase ABC. Press `Caps Lock` again: should return to Chinese.
2. Chinese input, tap left `Shift`: should enter lowercase ABC. Tap left `Shift` again: should return to Chinese.
3. Chinese input, tap left `Shift` to lowercase ABC, press `Caps Lock` to uppercase ABC, press `Caps Lock` again: should return to lowercase ABC.
4. Hold left `Shift` with letters or symbols to confirm normal Shift behavior.

### Notes

- This does not make macOS natively support Windows input logic. It emulates the workflow through Karabiner-Elements.
- The script backs up the existing Karabiner configuration and merges into the selected profile.
- The script only manages two rule groups: left Shift and Caps Lock. Other Karabiner rules are preserved.
- If input sources are changed through menus, other shortcuts, or third-party tools, the internal state variable may temporarily desync. Reset it with:

```bash
'/Library/Application Support/org.pqrs/Karabiner-Elements/bin/karabiner_cli' --set-variables '{"windows_caps_mode":0}'
```

### Use As A Codex Skill

This repository is also a Codex Skill. Copy it to:

```bash
~/.codex/skills/macos-windows-input-toggle
```

Then use:

```text
Use $macos-windows-input-toggle to configure my Mac for Windows-style Chinese/English and Caps Lock behavior.
```
