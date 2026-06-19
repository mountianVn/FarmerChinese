@echo off
setlocal

cd /d "%~dp0"

echo ========================================
echo Build FarmerChinese EXE
echo ========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Khong tim thay python trong PATH.
    echo Hay cai Python 3.10+ va tick "Add Python to PATH".
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Tao virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Tao virtual environment that bai.
        pause
        exit /b 1
    )
)

set "PY=.venv\Scripts\python.exe"

echo [INFO] Nang cap pip...
"%PY%" -m pip install --upgrade pip
if errorlevel 1 (
    echo [ERROR] Khong the nang cap pip.
    pause
    exit /b 1
)

echo [INFO] Cai dependencies...
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Cai requirements that bai.
    pause
    exit /b 1
)

echo [INFO] Cai PyInstaller...
"%PY%" -m pip install pyinstaller
if errorlevel 1 (
    echo [ERROR] Cai PyInstaller that bai.
    pause
    exit /b 1
)

echo [INFO] Xoa build cu...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo [INFO] Build EXE...
if exist FarmerChinese.spec (
    "%PY%" -m PyInstaller --noconfirm --clean FarmerChinese.spec
) else (
    "%PY%" -m PyInstaller ^
        --noconfirm ^
        --clean ^
        --windowed ^
        --name FarmerChinese ^
        --icon "logo.ico" ^
        --add-data "logo.ico;." ^
        --add-data "data;data" ^
        --add-data "assets;assets" ^
        --add-data "audio;audio" ^
        --add-data "database;database" ^
        main.py
)

if errorlevel 1 (
    echo [ERROR] Build that bai.
    pause
    exit /b 1
)

echo ========================================
echo Build thanh cong!
echo File EXE nam tai: dist\FarmerChinese\FarmerChinese.exe
echo ========================================
pause
