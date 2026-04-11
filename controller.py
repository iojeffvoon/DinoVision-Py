"""
Módulo de control: traduce las posiciones detectadas en acciones lógicas.
Maneja cooldowns, estados y la lógica específica de cada nivel de dificultad.
Retorna strings de comando para ser procesados por la UI u otras capas.
"""

import time

class GameController:
    """Controla la lógica del juego según el nivel de dificultad."""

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
        Retorna una tupla (estado_texto, color_bgr, command).
        
        Comandos posibles: "JUMP", "CROUCH", "RELEASE", "NORMAL", o None.

        Args:
            position_y: posición Y suavizada del jugador (None si no se detecta).
        """
        now = time.time()
        command = "NORMAL"

        if position_y is None:
            self._release_all()
            return "SIN DETECCIÓN", (100, 100, 100), "NORMAL"

        crouch_mode = self._config["crouch_mode"]

        # ── Detectar SALTO ────────────────────────────────────────────
        if position_y < self._jump_threshold:
            if self._state != "jumping":
                if now - self._last_jump_time > 0.4:  # Cooldown de salto
                    # En PyQt6 UI el JS manejará que el salto interrumpa el agachado automáticamente
                    self._last_jump_time = now
                    self._state = "jumping"
                    self._was_crouching = False
                    command = "JUMP"

            return "¡SALTANDO!", (0, 255, 0), command

        # ── Detectar AGACHARSE ────────────────────────────────────────
        elif position_y > self._crouch_threshold:
            if self._state != "crouching":
                if now - self._last_crouch_time > 0.2:  # Cooldown de agacharse
                    self._last_crouch_time = now
                    self._state = "crouching"
                    self._was_crouching = True
                    command = "CROUCH"

            return "¡AGACHADO!", (0, 0, 255), command

        # ── Posición NORMAL ───────────────────────────────────────────
        else:
            # Transición agachado → normal
            if self._state == "crouching":
                command = "RELEASE"

                # Modo fácil: subir desde agachado dispara salto automático
                if self._config.get("crouch_triggers_jump", False):
                    if now - self._last_jump_time > 0.35:
                        command = "JUMP"
                        self._last_jump_time = now
                    self._state = "normal"
                    self._was_crouching = False
                    if command == "JUMP":
                        return "¡SALTO IMPULSO!", (0, 255, 128), command
                    return "CORRIENDO", (255, 200, 0), command

            self._state = "normal"
            return "CORRIENDO", (255, 200, 0), command if command != "NORMAL" else "NORMAL"

    def _release_all(self):
        """Genera el reset lógico."""
        self._state = "normal"
        self._was_crouching = False

    def release(self):
        """Limpieza final al cerrar el programa."""
        self._release_all()
        return "RELEASE"
