@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ===================================================
echo   DinoVision 2.0 - Modo Prueba Local
echo ===================================================
echo.

if not exist venv_dino\Scripts\python.exe (
    echo [ERROR] No se encontro venv_dino. Ejecuta setup.bat primero.
    pause
    exit /b 1
)

venv_dino\Scripts\python.exe -m src.main

echo.
echo ===================================================
echo   Programa cerrado. Revisa si hay errores arriba.
echo ===================================================
pause