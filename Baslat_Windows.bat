@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -m venv .venv
  if errorlevel 1 goto sorun
)
if not exist ".venv\otodeger-installed" (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto sorun
  type nul > ".venv\otodeger-installed"
)
".venv\Scripts\python.exe" baslat.py
if errorlevel 1 goto sorun
exit /b 0
:sorun
echo.
echo Uygulama baslatilamadi. Yukaridaki ilk hata satirini kontrol edin.
pause
exit /b 1
