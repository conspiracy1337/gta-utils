@echo off
echo Building GTA Utils executable...
echo.

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
if exist "GTA UTILS.spec.bak" del "GTA UTILS.spec.bak"

echo Cleaning completed.
echo.

REM Install/upgrade required packages
echo Installing/upgrading dependencies...
pip install --upgrade pyinstaller PyQt5 pynput psutil pywin32 Pillow
echo.

REM Convert PNG to ICO if needed (in case appicon.png was updated)
echo Checking icon file...
python -c "from PIL import Image; img = Image.open('appicon.png'); img.save('appicon.ico', format='ICO', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]); print('Icon updated.')" 2>nul
echo.

REM Build with PyInstaller using spec file (windowless/no console)
echo Building executable with PyInstaller...
echo This may take a few minutes...
pyinstaller "GTAUTILS.spec" --clean

echo.
if exist "dist\GTA UTILS.exe" (
    echo ========================================
    echo SUCCESS: Executable created!
    echo ========================================
    echo Location: dist\GTA UTILS.exe
    echo.
    echo File size:
    dir "dist\GTA Utils.exe" | find "GTA UTILS.exe"
    echo.
    echo ========================================
    echo IMPORTANT NOTES:
    echo - First launch may take 10-15 seconds
    echo - Subsequent launches are faster
    echo ========================================
) else (
    echo ========================================
    echo ERROR: Build failed!
    echo ========================================
    echo Check the output above for errors.
    echo ========================================
)

echo.
pause
