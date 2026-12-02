# 发版流程

本仓库的发版是「源码 + tag + GitHub Actions 自动构建」三段式：CI 在 `windows-latest` 上
用 `DanduPet.spec` 打出 `DanduPet.exe`，push tag 时自动建 Release 并附上 exe、zip 和 SHA256。

## 0. 一次性准备

- 仓库名与地址（README 里引用了 `https://github.com/ttxl314/DanduPet`，改名后记得同步改 README / README.en.md / `Pillow` 之外的链接）。
- 仓库 About 建议填写：
  - Description：`Dandu 柳丁 — 纯 Python 的 Windows 桌面宠物｜透明置顶 / 可拖动 / 开机自启 / 单文件 exe`
  - Topics：`desktop-pet` `windows` `tkinter` `python` `pillow` `pyinstaller` `sprite-animation`
  - Social preview：上传 `docs/images/banner.png`
- 首次推送：

  ```bash
  git remote add origin https://github.com/ttxl314/DanduPet.git
  git push -u origin main
  git push origin v1.0.0
  ```

## 1. 改版本号（三处必须一致）

| 位置 | 字段 |
| --- | --- |
| `pet.pyw` | `__version__ = '1.0.0'` |
| `version_info.txt` | `filevers` / `prodvers` / `FileVersion` / `ProductVersion` |
| `CHANGELOG.md` | 新增一节 `## vX.Y.Z — YYYY-MM-DD` |

`tests/test_assets.py::RepoFilesTest::test_version_consistent` 会检查前两处是否一致。

## 2. 本地自检

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python -m PyInstaller DanduPet.spec --noconfirm
```

打包后**必须真的双击跑一次** `dist\DanduPet.exe`：看柳丁有没有出现在任务栏上方、
右键菜单五项是否都在、拖动是否镜像、`关于` 里的版本号是不是新的。
（`PET_CAPTURE=1` 可以自动截一张窗口图再退出，便于核对渲染。）

## 3. 提交并打 tag

```bash
git add -A
git commit -m "release: vX.Y.Z"
git tag -a vX.Y.Z -m "DanduPet vX.Y.Z"
git push origin main --tags
```

tag 推上去之后，`build.yml` 会：

1. 装依赖 → 跑测试 → 打包 exe；
2. 校验 exe 大小与版本信息；
3. 生成 `DanduPet-win64.zip` 与 `SHA256SUMS.txt`；
4. 用 `softprops/action-gh-release` 建 Release 并上传三个附件。

## 4. 补充 Release 说明

CI 用的是 `generate_release_notes` 自动生成的说明，内容偏少。发完版把
[`docs/release-notes-vX.Y.Z.md`](release-notes-v1.0.1.md) 的内容贴进 Release 描述，
再把本机那份 `SHA256SUMS.txt` 里的哈希核对一遍（CI 重新打包的哈希和本地不同，以 Release 附件的为准）。
现成的写法：

```bash
gh release edit vX.Y.Z --title "DanduPet vX.Y.Z" --notes-file docs\release-notes-vX.Y.Z.md
```

## 5. 不想等 CI？本地手动发版

```bash
python -m PyInstaller DanduPet.spec --noconfirm

# 打 zip + 校验值
copy LICENSE dist\; copy README.md dist\; copy README.en.md dist\
Compress-Archive -Path dist\DanduPet.exe,dist\LICENSE,dist\README.md,dist\README.en.md -DestinationPath dist\DanduPet-win64.zip -Force
(Get-FileHash dist\DanduPet.exe -Algorithm SHA256).Hash.ToLower() > dist\SHA256SUMS.txt

gh release create vX.Y.Z dist\DanduPet.exe dist\DanduPet-win64.zip dist\SHA256SUMS.txt \
  --title "DanduPet vX.Y.Z" --notes-file docs\release-notes-vX.Y.Z.md
```

## 注意

- `dist/`、`build/`、`pet-settings.json` 都在 `.gitignore` 里，**exe 不进 Git 历史**，只作为 Release 附件。
- 素材（`pets/*/spritesheet.webp` 3.1 MB、`docs/images/demo.gif` 0.9 MB）直接进仓库，方便别人跑源码。
- 如果换了精灵图，先跑 `python tools/make_assets.py` 重新生成 icon / demo.gif / banner，再提交。
