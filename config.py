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
SMOOTHING_WINDOW = 3             # Menor = menos latencia, mayor = más estable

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
        "jump_mode": "press",
        "crouch_mode": "hold",
        "crouch_triggers_jump": True,
        "use_shoulders": True,
        "game_speed": 4.5,
        "game_accel": 0.0005,
        "game_gap_min": 350,
        "game_gap_max": 750,
        "game_bird_dist": 10,
        "description": "FÁCIL: Distancia muy amplia entre obstáculos."
    },
    "normal": {
        "jump_offset": 0.07,
        "crouch_offset": 0.07,
        "jump_mode": "press",              # Pulso único de flecha arriba
        "crouch_mode": "hold",             # Mantener abajo mientras estés agachado
        "crouch_triggers_jump": True,      # Subir desde agachado = salto automático
        "use_shoulders": True,             # Usa hombros para detección más robusta
        "game_speed": 4.5,
        "game_accel": 0.0005,
        "game_gap_min": 180,
        "game_gap_max": 500,
        "game_bird_dist": 150,
        "description": (
            "NORMAL: Agáchate y sube rápido para SALTAR.\n"
            "       Agáchate y mantente abajo para AGACHARTE.\n"
            "       Detección con hombros (más estable)."
        ),
    },
    "dificil": {
        "jump_offset": 0.10,
        "crouch_offset": 0.10,
        "jump_mode": "press",              # Pulso de flecha arriba al detectar salto
        "crouch_mode": "hold",             # Mantener abajo mientras estés agachado
        "crouch_triggers_jump": False,     # Solo sube por encima del umbral = salto
        "use_shoulders": True,             # Usa hombros para detección más robusta
        "game_speed": 7.0,
        "game_accel": 0.0015,
        "game_gap_min": 100,
        "game_gap_max": 280,
        "game_bird_dist": 100,
        "description": (
            "DIFÍCIL: Salta o ponte de puntitas para SALTAR (↑).\n"
            "         Agáchate para mantener ABAJO (↓).\n"
            "         Umbrales más amplios, necesitas más movimiento."
        ),
    },
}

DEFAULT_LEVEL = "normal"

# ── Presets de sensibilidad (ajustables en vivo con teclas 1-6) ───────
# Offset menor = menos movimiento necesario = más sensible.
# Presets 1-5 son fijos. Preset 6 (Custom) permite ajuste manual con W/S/I/K.
SENSITIVITY_PRESETS = [
    {"name": "Minimo",   "offset": 0.05},   # Tecla 1: casi no te mueves
    {"name": "Bajo",     "offset": 0.08},   # Tecla 2: poco movimiento
    {"name": "Normal",   "offset": 0.10},   # Tecla 3: default fácil
    {"name": "Amplio",   "offset": 0.14},   # Tecla 4: default difícil
    {"name": "Extremo",  "offset": 0.18},   # Tecla 5: mucho movimiento
    {"name": "Custom",   "offset": 0.10},   # Tecla 6: ajustable con W/S I/K
]

# Índice inicial (0-based): 2 = "Normal" para fácil, 3 = "Amplio" para difícil
DEFAULT_SENSITIVITY_EASY = 2
DEFAULT_SENSITIVITY_HARD = 3
