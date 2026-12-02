# DanduPet v1.0.0 — 柳丁上桌面

第一个开源版本：一只透明、置顶、可拖动、能开机自启的橙色毛绒柳丁，常驻桌面陪你写代码。

## 下载

| 文件 | 说明 |
| --- | --- |
| `DanduPet.exe` | Windows x64 单文件，双击即用，**不用装 Python 或 Pillow** |
| `DanduPet-win64.zip` | exe + LICENSE + README，解压到任意目录运行 |
| `SHA256SUMS.txt` | 校验值 |

校验（PowerShell）：

```powershell
Get-FileHash .\DanduPet.exe -Algorithm SHA256
```

## 亮点

- **透明无边框**，只有柳丁本体可见，永远置顶；一块精灵图驱动 `idle` / `walk` 动画。
- **拖动跟手**：移动时播放走路动画，并按拖动方向实时左右镜像。
- **单击**展开介绍气泡；**右键**调尺寸（微/小/中/大/特大）、开关开机自启、看版本、退出。
- **开机自启不写注册表**：在「启动」文件夹放 `.lnk`，被组策略/安全软件拦注册表也能用；
  程序换了位置，运行一次会自动修正自启路径。
- **可扩展**：`pets/<id>/pet.json` + 一张精灵图就能加新宠物。
- 单文件 exe 21 MB，内置 Python 3.11、tkinter、Pillow 与素材。

## 本版修复

- 初始位置改按屏幕**工作区**计算，不再被任务栏压住 8 px。
- 新增 `--version` 与右键菜单「关于 DanduPet v1.0.0」。
- 打包配置加入图标与 Windows 版本信息，剔除 numpy/scipy 等无用依赖：exe 32 MB → 21 MB。

## 已知问题

- PyInstaller 单文件 exe 可能被杀软误报；源码全在仓库里，可自行 `python -m PyInstaller DanduPet.spec --noconfirm` 打包。
- Windows SmartScreen 会拦未签名 exe：「更多信息」→「仍要运行」。
- 仅支持 Windows 10/11 x64；多显示器下位置按主屏工作区计算，挪一次即可。

## 完整更新日志

见 [CHANGELOG.md](https://github.com/ttxl314/DanduPet/blob/main/CHANGELOG.md)。
