"""
Módulo de control: traduce las posiciones detectadas en teclas del juego.
Maneja cooldowns, estados y la lógica específica de cada nivel de dificultad.
Usa ctypes (keyboard_input) para envío de teclas de baja latencia (~microsegundos).
"""

import time
import keyboard_input as kb


class GameController:
    """Controla las teclas del Chrome Dino según el nivel de dificultad."""

    def __init__(self, level_config, normal_position):
        """
        Args:
            level_config: diccionario del nivel seleccionado (de config.LEVELS).
            normal_position: posición Y calibrada del usuario parado normalmente.
        """
        self._config = level_config
        self._normal_pos = normal_position

        # Calcular umbrales
        self._jump_threshold = normal_position - level_config["jump_offset"]
        self._crouch_threshold = normal_position + level_config["crouch_offset"]

        # Estado de la máquina de estados
        self._state = "normal"       # "normal", "jumping", "crouching"
        self._prev_state = "normal"

        # Cooldowns
        self._last_jump_time = 0.0
        self._last_crouch_time = 0.0

        # Para modo fácil: detectar transición agachado→normal como salto
        self._was_crouching = False

    @property
    def jump_threshold(self):
        return self._jump_threshold

    @property
    def crouch_threshold(self):
        return self._crouch_threshold

    @property
    def state(self):
        return self._state

    def set_sensitivity(self, offset):
        """Recalcula los umbrales con un nuevo offset (cambia sensibilidad en vivo)."""
        self._jump_threshold = self._normal_pos - offset
        self._crouch_threshold = self._normal_pos + offset

    def adjust_jump(self, delta):
        """Mueve el umbral de salto. delta>0 = línea baja (más fácil)."""
        self._jump_threshold += delta

    def adjust_crouch(self, delta):
        """Mueve el umbral de agacharse. delta>0 = línea baja (más difícil)."""
        self._crouch_threshold += delta

    def update(self, position_y):
        """
        Actualiza el estado del controlador basándose en la posición Y actual.
        Retorna una tupla (estado_texto, color_bgr) para mostrar en pantalla.

        Args:
            position_y: posición Y suavizada del jugador (None si no se detecta).
        """
        now = time.time()

        if position_y is None:
            self._release_all()
            return "SIN DETECCIÓN", (100, 100, 100)

        crouch_mode = self._config["crouch_mode"]

        # ── Detectar SALTO ────────────────────────────────────────────
        if position_y < self._jump_threshold:
            if self._state != "jumping":
                if now - self._last_jump_time > 0.4:  # Cooldown de salto
                    # Soltar agachado si estaba
                    if self._state == "crouching":
                        kb.release_key(kb.VK_DOWN)

                    kb.press_key(kb.VK_UP)
                    self._last_jump_time = now
                    self._state = "jumping"
                    self._was_crouching = False

            return "¡SALTANDO!", (0, 255, 0)

        # ── Detectar AGACHARSE ────────────────────────────────────────
        elif position_y > self._crouch_threshold:
            if self._state != "crouching":
                if now - self._last_crouch_time > 0.2:  # Cooldown de agacharse
                    if crouch_mode == "hold":
                        kb.hold_key(kb.VK_DOWN)
                    else:
                        kb.press_key(kb.VK_DOWN)
                    self._last_crouch_time = now
                    self._state = "crouching"
                    self._was_crouching = True

            return "¡AGACHADO!", (0, 0, 255)

        # ── Posición NORMAL ───────────────────────────────────────────
        else:
            # Transición agachado → normal
            if self._state == "crouching":
                kb.release_key(kb.VK_DOWN)

                # Modo fácil: subir desde agachado dispara salto automático
                if self._config.get("crouch_triggers_jump", False):
                    if now - self._last_jump_time > 0.35:
                        kb.press_key(kb.VK_UP)
                        self._last_jump_time = now
                    self._state = "normal"
                    self._was_crouching = False
                    return "¡SALTO IMPULSO!", (0, 255, 128)

            self._state = "normal"
            return "CORRIENDO", (255, 200, 0)

    def _release_all(self):
        """Suelta todas las teclas y resetea al estado normal."""
        if self._state == "crouching":
            kb.release_key(kb.VK_DOWN)
        self._state = "normal"
        self._was_crouching = False

    def release(self):
        """Limpieza final al cerrar el programa."""
        self._release_all()
