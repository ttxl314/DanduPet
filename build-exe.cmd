@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo  打包 DanduPet 成单文件 exe
echo ==========================================
echo [1/2] 安装依赖（Pillow + PyInstaller）...
python -m pip install -r requirements-dev.txt
echo.
echo [2/2] 用 DanduPet.spec 打包（图标 / 版本信息 / 素材都在 spec 里）...
python -m PyInstaller DanduPet.spec --noconfirm
echo.
echo 完成！产物：%~dp0dist\DanduPet.exe
echo 拷到任意 Windows x64 电脑双击即可，不用装 Python / Pillow。
pause
