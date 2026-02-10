@echo off
REM ============================================================
REM  NetManager — Build portable Windows executable
REM  Output: dist\NetManager\  (copy this whole folder anywhere)
REM ============================================================

echo.
echo  Building NetManager...
echo.

REM Install build dependencies if needed
pip install pyinstaller >nul 2>&1

REM Clean previous build
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

REM Run PyInstaller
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
echo  ============================================================
echo   BUILD COMPLETE
echo   Output: dist\NetManager\
echo.
echo   To run:  dist\NetManager\NetManager.exe
echo   To distribute: copy the entire NetManager folder.
echo  ============================================================
echo.
pause
