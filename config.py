"""
Configuración global del proyecto Dino Cam Control.
Contiene constantes, parámetros de cámara y umbrales por nivel de dificultad.
"""

# ── Cámara ────────────────────────────────────────────────────────────
CAMERA_INDEX = 0
CAMERA_WIDTH = 320
CAMERA_HEIGHT = 240
CAMERA_FPS = 30

# ── MediaPipe Pose ────────────────────────────────────────────────────
POSE_MODEL_COMPLEXITY = 0        # 0 = lite (rápido), 1 = full, 2 = heavy
POSE_MIN_DETECTION_CONF = 0.6
POSE_MIN_TRACKING_CONF = 0.6
POSE_SMOOTH_LANDMARKS = True

# ── Calibración ───────────────────────────────────────────────────────
CALIBRATION_SECONDS = 3          # Duración de la fase de calibración
SMOOTHING_WINDOW = 5             # Cuántos frames promediar para suavizar

# ── Tiempos de cooldown (segundos) ────────────────────────────────────
JUMP_COOLDOWN = 0.4              # Tiempo mínimo entre saltos
CROUCH_COOLDOWN = 0.2            # Tiempo mínimo entre agacharse

# ── Niveles de dificultad ─────────────────────────────────────────────
# Cada nivel define:
#   - jump_offset:   cuánto debe subir la nariz respecto a la posición normal
#   - crouch_offset: cuánto debe bajar la nariz respecto a la posición normal
#   - jump_mode:     "press" = pulso único, "hold" = mantener mientras estés arriba
#   - crouch_mode:   "hold" = mantener agachado, "press" = pulso único
#   - use_shoulders: usar hombros además de nariz para mejor detección
#   - description:   texto descriptivo del nivel

LEVELS = {
    "facil": {
        "jump_offset": 0.07,
        "crouch_offset": 0.07,
        "jump_mode": "press",      # Agacharte y subir dispara un salto (pulso)
        "crouch_mode": "hold",     # Mantener abajo mientras estés agachado
        "use_shoulders": True,     # Usa hombros para detección más robusta
        "description": (
            "FÁCIL: Agáchate y sube rápido para SALTAR.\n"
            "       Agáchate y mantente abajo para AGACHARTE.\n"
            "       Detección con hombros (más estable)."
        ),
    },
    "dificil": {
        "jump_offset": 0.10,
        "crouch_offset": 0.10,
        "jump_mode": "press",      # Pulso de flecha arriba al detectar salto
        "crouch_mode": "hold",     # Mantener abajo mientras estés agachado
        "use_shoulders": True,     # Usa hombros para detección más robusta
        "description": (
            "DIFÍCIL: Salta o ponte de puntitas para SALTAR (↑).\n"
            "         Agáchate para mantener ABAJO (↓).\n"
            "         Umbrales más amplios, necesitas más movimiento."
        ),
    },
}

DEFAULT_LEVEL = "facil"
