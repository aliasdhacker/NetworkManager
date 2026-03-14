@echo off
REM ============================================================
REM  NetManager — Build, package, and zip
REM  Output: dist\NetManager\          (portable folder)
REM          dist\NetManager.zip       (ready to distribute)
REM ============================================================

echo.
echo  [1/3] Installing build dependencies...
echo.
pip install pyinstaller >nul 2>&1

REM Clean previous build
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo.
echo  [2/3] Building executable with PyInstaller...
echo.
pyinstaller netmanager.spec --noconfirm

if %errorlevel% neq 0 (
    echo.
    echo  BUILD FAILED. Check the errors above.
    pause
    exit /b 1
)

REM Copy the data folder placeholder (DB will be auto-created on first run)
if not exist dist\NetManager\data mkdir dist\NetManager\data

echo.
echo  [3/3] Packaging dist\NetManager.zip...
echo.
powershell -NoProfile -Command "Compress-Archive -Path 'dist\NetManager\*' -DestinationPath 'dist\NetManager.zip' -Force"

if %errorlevel% neq 0 (
    echo.
    echo  ZIP FAILED. Build succeeded but packaging failed.
    pause
    exit /b 1
)

echo.
echo  ============================================================
echo   BUILD COMPLETE
echo.
echo   Folder: dist\NetManager\
echo   Zip:    dist\NetManager.zip
echo.
echo   To run:  dist\NetManager\NetManager.exe
echo  ============================================================
echo.
pause
