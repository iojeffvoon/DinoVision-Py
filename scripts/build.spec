# -*- mode: python ; coding: utf-8 -*-

import os
import sys

# Buscar dinámicamente el ejecutable de proceso de QtWebengine (CRÍTICO para pyqt6-webengine empaquetado)
binaries = []
try:
    import PyQt6
    qt_bin_dir = os.path.join(os.path.dirname(PyQt6.__file__), 'Qt6', 'bin')
    webengine_process = os.path.join(qt_bin_dir, 'QtWebEngineProcess.exe')
    if os.path.exists(webengine_process):
        binaries.append((webengine_process, 'PyQt6/Qt6/bin'))
except ImportError:
    pass

a = Analysis(
    ['src/main.py'],
    pathex=['.'],
    binaries=binaries,
    datas=[('web', 'web')],
    hiddenimports=['mediapipe', 'cv2', 'PyQt6.QtWebEngineCore'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='DinoVision',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DinoVision',
)
