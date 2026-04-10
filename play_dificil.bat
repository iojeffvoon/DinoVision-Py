@echo off
chcp 65001 >nul 2>&1

if not exist venv_dino\Scripts\python.exe (
    echo [ERROR] No se encontro el entorno virtual.
    echo Ejecuta 'setup.bat' primero.
    pause
    exit /b 1
)

echo Iniciando Dino Cam Control (Modo Dificil)...
echo.
venv_dino\Scripts\python.exe main.py --nivel dificil
pause
