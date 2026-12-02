![Dandu 柳丁](docs/images/banner.png)

**简体中文** ｜ [English](README.en.md)

# Dandu 柳丁 · Windows 桌面宠物

> 一只透明、置顶、可拖动、能开机自启的橙色毛绒柳丁，常驻桌面陪你写代码、做研究、解决难题。
>
> 纯 **Python + tkinter + Pillow**，无框架、无注册表、无后台服务；打包后是**一个 21 MB 的单文件 exe**，目标机器不用装 Python。

![演示](docs/images/demo.gif)

## 特性

- **透明无边框窗口**：`-transparentcolor` 抠掉洋红底，只有柳丁本体可见，永远置顶。
- **精灵图动画**：一张 `1536×2288` 的 `webp`（8 列 × 11 行，每帧 `192×208`）驱动 idle / walk 两套动画。
- **跟手拖动**：按住拖动时切到 walk 动画，并按拖动方向**实时左右镜像**；松手回到 idle。
- **单击气泡**：单击柳丁展开/收起介绍气泡（名字、简介）。
- **右键菜单**：选择宠物 / 尺寸（微·小·中·大·特大）/ 开机自启 / 关于 / 退出。
- **开机自启不写注册表**：在「启动」文件夹里放一个 `.lnk` 快捷方式，注册表 Run 键被策略拦住时照样能自启；程序被移动位置后，运行一次会自动把自启路径改成新路径。
- **可扩展**：`pets/<id>/pet.json` + 一张精灵图 = 一只新宠物，右键菜单自动列出。
- **单文件 exe**：PyInstaller `--onefile --noconsole`，内置 Python、tkinter、Pillow 与素材。

## 下载

到 [Releases](https://github.com/ttxl314/DanduPet/releases) 下载 `DanduPet.exe`（Windows x64，单文件，约 21 MB），双击即用。

> 校验方式：Release 说明里附了 `SHA256SUMS.txt`，PowerShell 里跑
> `Get-FileHash .\DanduPet.exe -Algorithm SHA256` 对比即可。

## 快速开始

### 用 exe（推荐，什么都不用装）

1. 下载 `DanduPet.exe`；
2. 双击运行，柳丁出现在主屏右下角任务栏上方；
3. 拖到喜欢的位置，右键可调尺寸、勾「开机自启」。

### 从源码运行

```bash
git clone https://github.com/ttxl314/DanduPet.git
cd DanduPet
python -m pip install -r requirements.txt   # 只需要 Pillow
pythonw pet.pyw                             # pythonw：不带黑窗口
```

也可以直接双击：

| 文件 | 作用 |
| --- | --- |
| `start-pet.vbs` | 无黑窗启动（推荐，`pythonw` + 隐藏窗口） |
| `start-pet.cmd` | 上面那个 vbs 的转调入口，方便看到报错 |
| `enable-autostart.cmd` / `disable-autostart.cmd` | 命令行开关开机自启 |

> 所有脚本文件名都用英文（Windows 下双击运行行为不变），命令提示符里也好敲。

依赖：Windows 10/11 x64、Python 3.9+（自带 tkinter）、[Pillow](https://pypi.org/project/pillow/)。
开发/打包用的是 Python 3.11.15 + Pillow 12.2.0。

## 使用

![桌面右下角的柳丁](docs/images/screenshot.png)

| 操作 | 效果 |
| --- | --- |
| 拖动柳丁 | 移动位置，拖动过程中播放 walk 动画，朝左/朝右自动镜像 |
| 单击柳丁 | 展开 / 收起介绍气泡 |
| 右键柳丁 | 菜单：选择宠物、尺寸、开机自启、关于、退出 |
| 右键 → 尺寸 | 微 0.5× / 小 0.65× / 中 0.85× / 大 1.05× / 特大 1.25× |
| 右键 → 退出 | 关掉宠物（自启仍是开启状态，下次开机会再出来） |

设置保存在程序旁边的 `pet-settings.json`（`scale`、`selectedPetId`），删掉就恢复默认。

## 自己打包 exe

```bat
python -m pip install -r requirements-dev.txt
python -m PyInstaller DanduPet.spec --noconfirm
```

产物是 `dist\DanduPet.exe`。也可以双击 `build-exe.cmd`（会顺便装依赖）。

打包配置在 `DanduPet.spec` 里：单文件、无控制台、内置 `pets/` 素材、图标 `assets/icon.ico`、
版本信息 `version_info.txt`，并 `excludes` 掉 numpy/scipy 等科学计算库——只是读图，用不上，去掉后 exe 从 32 MB 降到 21 MB。

## 添加一只新宠物

1. 在 `pets/` 下新建文件夹，比如 `pets/mochi/`；
2. 放一张透明底精灵图和不含 BOM 的 `pet.json`；
3. 重新启动（或右键 → 选择宠物）。

`pets/<id>/pet.json`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 唯一 id，建议与文件夹同名 |
| `displayName` | string | 显示名（气泡标题、菜单项） |
| `description` | string | 简介（气泡正文） |
| `spritesheetPath` | string | 精灵图文件名，默认 `spritesheet.webp` |
| `scale` | number | 默认显示缩放，`0.85` 表示 192×208 缩到 163×177 |
| `frame` | object | `{width, height, cols, rows}`，要求 `cols*width` = 图宽、`rows*height` = 图高 |
| `animations` | object | 命名动画：`row`、`startCol`、`count`、`fps`；`idle` 是待机，`walk` 是拖动 |

```json
{
  "id": "dandu",
  "displayName": "Dandu 柳丁",
  "description": "一只温暖好奇、专注又有韧性的橙色毛绒柳丁伙伴。",
  "spritesheetPath": "spritesheet.webp",
  "frame": { "width": 192, "height": 208, "cols": 8, "rows": 11 },
  "animations": {
    "idle": { "row": 0, "startCol": 0, "count": 7, "fps": 8 },
    "walk": { "row": 1, "startCol": 0, "count": 8, "fps": 12 }
  }
}
```

**精灵图规范**：透明底 PNG/WebP，N 行 × M 列等宽格子，每格四周留白一致（程序按格子裁剪，不自动对齐）。
柳丁这张是 `1536×2288` → `192×208` 的 8×11 网格，共 88 格，目前用了 idle、walk、wave、look、cry、talk 6 行。

> 打包版 exe 旁边如果放一个 `pets/` 目录，程序会**优先用它**（方便给 exe 换宠物，不用重新打包）。

## 项目结构

```
DanduPet/
├── pet.pyw                 # 主程序（窗口 / 动画 / 拖动 / 菜单 / 自启）
├── pets/dandu/             # 默认宠物：pet.json + spritesheet.webp
├── DanduPet.spec           # PyInstaller 打包配置
├── version_info.txt        # exe 的 Windows 版本信息
├── assets/icon.ico         # exe / 快捷方式图标（由 tools/make_assets.py 生成）
├── docs/
│   ├── images/             # banner、demo.gif、宠物立绘
│   └── RELEASING.md        # 发版流程
├── tools/make_assets.py    # 从精灵图生成图标 / 动图 / banner
├── tests/                  # pet.json 与素材的一致性检查
├── start-pet.vbs / start-pet.cmd
├── enable-autostart.cmd / disable-autostart.cmd
└── build-exe.cmd
```

## 开发

```bash
python -m pip install -r requirements-dev.txt

# 跑测试（校验 pet.json 字段、网格尺寸、动画越界、图标是否存在）
python -m unittest discover -s tests -v

# 改完素材后重新生成 icon / demo.gif / banner
python tools/make_assets.py
```

程序本身还有两个开发期开关：

- `python pet.pyw --version` 打印版本；
- `python pet.pyw --autostart on|off` 命令行开关自启（`enable-autostart.cmd` 就是这么调的）；
- 环境变量 `PET_CAPTURE=1`：启动后自动截一张窗口图存成 `capture.png` 再退出，用来核对渲染效果。

发版请看 [docs/RELEASING.md](docs/RELEASING.md)。

## 常见问题

**打开就没了 / 双击没反应？**
exe 是 `--noconsole` 的窗口程序，启动失败不会弹黑框。用源码跑 `python pet.pyw` 看报错，
或 `python pet.pyw --version` 确认能起来。多数情况是杀软直接删了 exe。

**杀毒软件报毒？**
PyInstaller 单文件 exe 被误报很常见（自解压 + 未签名）。源码全在这里，可以自己打包：

```bat
python -m PyInstaller DanduPet.spec --noconfirm
```

**Windows 提示「已保护你的电脑」？**
SmartScreen 对无签名 exe 的默认拦截：点「更多信息」→「仍要运行」。

**多显示器 / 换了缩放比例，位置不对？**
默认位置按主屏工作区算（任务栏上方 40 px）。窗口坐标用的是 Tk 的逻辑像素，改了 DPI 缩放后拖动一次就好。

**开机没自启？**
右键勾掉再勾一次「开机自启」，程序会把 `.lnk` 重写成当前路径；也可以双击 `enable-autostart.cmd`。
把整个文件夹挪到别的路径后，务必重新开启一次。

**为什么不用注册表自启？**
早期版本写 `HKCU\...\Run`，在部分安全软件/组策略下会被拒（WinError 5）。改成「启动」文件夹的 `.lnk` 后不需要任何特殊权限。

## 许可

[MIT](LICENSE)。柳丁的精灵图与形象素材一起开源，作者保留署名权：使用时请保留 `docs/images/banner.png` 或 README 里的出处说明。

---

如果你也养了一只，欢迎 PR 把 `pets/<你的宠物>/` 加进来 🙂
