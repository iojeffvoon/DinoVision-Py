@echo off
chcp 65001 >nul 2>&1
echo ===================================================
echo   Dino Cam Control - Instalacion
echo ===================================================
echo.

REM Verificar Python 3.11
py -3.11 --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.11 no encontrado!
    echo.
    echo Descarga Python 3.11 de:
    echo   https://www.python.org/downloads/release/python-3119/
    echo.
    echo IMPORTANTE: Marca "Add Python to PATH" durante la instalacion.
    echo.
    pause
    exit /b 1
)

echo [OK] Python 3.11 encontrado.
echo.

REM Crear entorno virtual
echo Creando entorno virtual (venv_dino)...
py -3.11 -m venv venv_dino
if %errorlevel% neq 0 (
    echo [ERROR] No se pudo crear el entorno virtual.
    pause
    exit /b 1
)
echo [OK] Entorno virtual creado.
echo.

REM Instalar dependencias
echo Instalando dependencias (esto puede tardar 1-2 minutos)...
venv_dino\Scripts\python.exe -m pip install --upgrade pip >nul 2>&1
venv_dino\Scripts\python.exe -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Fallo al instalar dependencias.
    pause
    exit /b 1
)

echo.
echo ===================================================
echo   Instalacion completada!
echo.
echo   Para jugar haz doble-clic en:
echo     play.bat          (modo facil)
echo     play_dificil.bat  (modo dificil)
echo ===================================================
pause
