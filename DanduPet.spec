# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置：单文件、无控制台窗口。

    python -m PyInstaller DanduPet.spec --noconfirm

产物：dist/DanduPet.exe（内置 Python + tkinter + Pillow + pets/ 素材）。
"""

a = Analysis(
    ['pet.pyw'],
    pathex=[],
    binaries=[],
    datas=[('pets', 'pets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # 宠物只用 Pillow 读图，不需要科学计算库；排除掉能把 exe 减小一半左右
    excludes=['numpy', 'scipy', 'pandas', 'matplotlib', 'IPython', 'pytest', 'setuptools'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='DanduPet',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,                 # UPX 压缩容易触发杀软误报，发布版不做压缩
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico',
    version='version_info.txt',
)
