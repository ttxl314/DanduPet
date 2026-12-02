# 更新日志

版本号同时出现在 `pet.pyw` 的 `__version__`、`version_info.txt` 的 `FileVersion` 和 git tag 上，
发版前用 `tests/test_assets.py` 里的版本一致性用例兜底。

## v1.0.1 — 2026-12-02

面向国际化的整理版，功能与 v1.0.0 完全一致。

- 「关于」对话框改为**中英双语**（中文段在上，英文段在下，中间用分隔线隔开）。
- README 顶部新增**语言切换**：中文页 → [English](README.en.md)，英文页反向链接回中文。
- **脚本文件名全部改成英文**（Windows 下双击行为不变）：
  `启动宠物.vbs` → `start-pet.vbs`、`启动宠物.cmd` → `start-pet.cmd`、
  `开启自启.cmd` → `enable-autostart.cmd`、`关闭自启.cmd` → `disable-autostart.cmd`、
  `打包exe.cmd` → `build-exe.cmd`。
- 版本号同步到 1.0.1：`pet.pyw` 的 `__version__` 与 `version_info.txt` 的 `FileVersion` / `ProductVersion`。

## v1.0.0 — 2026-08-28

首个开源版本，对应 `dist\DanduPet.exe`（21 MB，Windows x64）。

**功能**

- 透明无边框、置顶的桌面宠物窗口，`-transparentcolor` 抠图。
- 精灵图动画：`idle`（待机 7 帧）与 `walk`（拖动 8 帧），按帧率计时切换。
- 拖动跟手，按拖动方向实时左右镜像。
- 单击展开/收起介绍气泡（名字 + 简介）。
- 右键菜单：选择宠物、尺寸（微 0.5× / 小 0.65× / 中 0.85× / 大 1.05× / 特大 1.25×）、开机自启、关于、退出。
- 开机自启走「启动」文件夹的 `.lnk`，不写注册表；程序被移动后运行一次会自愈路径。
- 多宠物：自动扫描 `pets/*/pet.json`，exe 同级的 `pets/` 可覆盖内置素材。
- 设置持久化到程序旁的 `pet-settings.json`（尺寸、当前宠物）。

**打包**

- PyInstaller 单文件 + 无控制台，内置 Python 3.11、tkinter、Pillow、素材。
- 加入 exe 图标 `assets/icon.ico` 与 Windows 版本信息 `version_info.txt`。
- `excludes` 掉 numpy/scipy 等用不到的科学计算库：32 MB → 21 MB。
- 关闭 UPX 压缩，减少杀软误报。

**本版修复**

- 初始位置改为按屏幕**工作区**计算，不再被任务栏压住 8 px。
- 新增 `--version` 与右键菜单「关于」。
- 补齐开源仓库所需文件：README（中/英）、LICENSE、CHANGELOG、`.gitignore`、
  素材生成脚本 `tools/make_assets.py`、素材校验测试、GitHub Actions 构建/发版流程。
