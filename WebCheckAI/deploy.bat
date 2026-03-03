@echo off
REM ============================================================
REM  WebCheckAI - Production Build & Package Script
REM  Run this on your PC to prepare the deployment zip for ARM
REM ============================================================

echo [1/4] Building frontend...
cd /d d:\WebCheckAI\frontend
call npm run build
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Frontend build failed!
    exit /b 1
)

echo [2/4] Copying dist to backend...
if exist "d:\WebCheckAI\backend\dist" rmdir /S /Q "d:\WebCheckAI\backend\dist"
xcopy /E /I /Q "d:\WebCheckAI\frontend\dist" "d:\WebCheckAI\backend\dist"

echo [3/4] Packaging backend for ARM...
cd /d d:\WebCheckAI
if exist "WebCheckAI-ARM.zip" del "WebCheckAI-ARM.zip"
REM Package backend folder (includes dist/, app/, data/, requirements.txt)
powershell -Command "Compress-Archive -Path 'backend\*' -DestinationPath 'WebCheckAI-ARM.zip' -Force"

echo [4/4] Done! Output: d:\WebCheckAI\WebCheckAI-ARM.zip
echo.
echo === ARM Deployment Instructions ===
echo 1. Copy WebCheckAI-ARM.zip to ARM board
echo 2. unzip WebCheckAI-ARM.zip -d /opt/webcheckai
echo 3. cd /opt/webcheckai ^&^& pip install -r requirements.txt
echo 4. uvicorn app.main:app --host 0.0.0.0 --port 8000
echo ====================================
