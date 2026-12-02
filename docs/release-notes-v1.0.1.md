# DanduPet v1.0.1 — 双语关于 + 英文文件名

功能与 v1.0.0 一致的小版本：把「给人看的地方」补齐英文，并把仓库里的文件名统一成英文。

## 下载

| 文件 | 说明 |
| --- | --- |
| `DanduPet.exe` | Windows x64 单文件，双击即用，不用装 Python / Pillow |
| `DanduPet-win64.zip` | exe + LICENSE + 中英 README |
| `SHA256SUMS.txt` | 校验值 |

```powershell
Get-FileHash .\DanduPet.exe -Algorithm SHA256
```

## 本版变化

- **「关于」双语**：右键 → 关于 DanduPet v1.0.1，中文说明在上、英文说明在下。
- **README 语言切换**：仓库首页顶部 `简体中文 ｜ English` 互链。
- **文件名统一英文**（双击行为不变）：
  - `启动宠物.vbs` → `start-pet.vbs`
  - `启动宠物.cmd` → `start-pet.cmd`
  - `开启自启.cmd` → `enable-autostart.cmd`
  - `关闭自启.cmd` → `disable-autostart.cmd`
  - `打包exe.cmd` → `build-exe.cmd`

## 兼容性

从 v1.0.0 升级：直接替换 exe 即可，`pet-settings.json`（尺寸 / 当前宠物）沿用。
自启快捷方式若指向旧路径，运行一次新版或双击 `enable-autostart.cmd` 会自动改写。

## 完整更新日志

见 [CHANGELOG.md](https://github.com/ttxl314/DanduPet/blob/main/CHANGELOG.md)。
