"""
Módulo de teclado de baja latencia usando ctypes (Windows).
Envía eventos de teclado directamente al sistema operativo via Win32 API,
sin overhead de librerías Python intermedias.

Latencia: ~0.01ms (vs ~10-50ms de pyautogui).
"""

import ctypes

_user32 = ctypes.windll.user32

# ── Constantes de Windows ─────────────────────────────────────────────
KEYEVENTF_KEYUP = 0x0002

# ── Virtual Key Codes ─────────────────────────────────────────────────
VK_UP = 0x26       # Flecha arriba  (saltar en Chrome Dino)
VK_DOWN = 0x28     # Flecha abajo   (agacharse en Chrome Dino)
VK_SPACE = 0x20    # Barra espaciadora


def press_key(vk_code):
    """Pulsa y suelta una tecla instantáneamente (~microsegundos)."""
    _user32.keybd_event(vk_code, 0, 0, 0)
    _user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)


def hold_key(vk_code):
    """Mantiene una tecla presionada (key down)."""
    _user32.keybd_event(vk_code, 0, 0, 0)


def release_key(vk_code):
    """Suelta una tecla presionada (key up)."""
    _user32.keybd_event(vk_code, 0, KEYEVENTF_KEYUP, 0)
