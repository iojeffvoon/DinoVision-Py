@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0\.."

echo ===================================================
echo   Construyendo ejecutable standalone
echo ===================================================
echo.

if not exist venv_dino\Scripts\activate.bat (
    echo [ERROR] No se encontro el entorno virtual "venv_dino".
    echo Por favor, ejecuta 'setup.bat' primero.
    pause
    exit /b 1
)

echo [1/3] Activando entorno virtual...
call venv_dino\Scripts\activate.bat

echo [2/3] Verificando PyInstaller...
python -m pip install pyinstaller >nul 2>&1

echo [3/3] Ejecutando compilacion...
pyinstaller scripts\build.spec --clean -y

echo.
echo ===================================================
echo   Fin de construccion. 
echo   Busca tu ejecutable en la carpeta "dist\DinoVision"
echo ===================================================
pause