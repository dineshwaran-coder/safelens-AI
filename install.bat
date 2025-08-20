@echo off
echo Installing SafeLens - Violence Detection System
echo =============================================

echo.
echo Installing Python dependencies...
pip install ultralytics opencv-python numpy Pillow

echo.
echo Creating logs directory...
if not exist "logs" mkdir logs

echo.
echo Creating models directory...
if not exist "models" mkdir models

echo.
echo Installation complete!
echo.
echo To run SafeLens, execute: python safelens_main.py
echo.
pause
