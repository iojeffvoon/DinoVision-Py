"""
Motor asíncrono para captura y procesamiento (Phase 3).
Mueve el procesamiento de cámara y MediaPipe a un hilo separado (Producer)
para no bloquear la GUI de PyQt6 (Consumer).
"""

import time
import cv2
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap

from src.core.config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS,
    POSE_MODEL_COMPLEXITY, POSE_MIN_DETECTION_CONF,
    POSE_MIN_TRACKING_CONF, POSE_SMOOTH_LANDMARKS,
    CALIBRATION_SECONDS, LEVELS, DEFAULT_SENSITIVITY_EASY, DEFAULT_SENSITIVITY_HARD,
    SENSITIVITY_PRESETS
)
from src.vision.camera import CameraCapture
from src.vision.detector import PoseDetector
from src.logic.controller import GameController

class CameraThread(QThread):
    # Señales para comunicación con la GUI
    frame_ready = pyqtSignal(QPixmap)
    action_ready = pyqtSignal(str, tuple, str)  # status_text, status_color, command
    calibration_done = pyqtSignal(float)
    fps_update = pyqtSignal(float)

    def __init__(self, level_name):
        super().__init__()
        self.level_name = level_name
        self._running = False
        
        # Asignar prioridad alta pasándolo a run para evitar error de thread is not running
        
        self.cap = None
        self.detector = None
        self.controller = None

    def run(self):
        self._running = True
        self.setPriority(QThread.Priority.HighPriority)
        
        # 1. Inicialización
        level_config = LEVELS[self.level_name]
        
        self.cap = CameraCapture(CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS)
        self.cap.start()
        
        self.detector = PoseDetector(
            model_complexity=POSE_MODEL_COMPLEXITY,
            min_detection=POSE_MIN_DETECTION_CONF,
            min_tracking=POSE_MIN_TRACKING_CONF,
            smooth=POSE_SMOOTH_LANDMARKS,
        )

        use_shoulders = level_config["use_shoulders"]

        # 2. Bucle de calibración
        start = time.time()
        samples = []

        while self._running and time.time() - start < CALIBRATION_SECONDS:
            success, image = self.cap.read()
            if not success:
                time.sleep(0.01)
                continue

            image = cv2.flip(image, 1)
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.detector.process(rgb)
            self.detector.draw_landmarks(image, results)

            pos_y = self.detector.get_position_y(results, use_shoulders)
            if pos_y is not None:
                samples.append(pos_y)

            remaining = CALIBRATION_SECONDS - int(time.time() - start)
            
            # Dibujar en el frame de calibración
            cv2.rectangle(image, (0, 0), (CAMERA_WIDTH, 50), (0, 0, 0), -1)
            cv2.putText(image, f"Calibrando... {remaining}s", (10, 22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            cv2.putText(image, "Parate normalmente", (10, 42),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

            self._emit_frame(image)
            time.sleep(0.03)

        if not self._running:
            self._cleanup()
            return

        # Calcular posición normal
        if samples:
            trim = max(1, len(samples) // 5)
            trimmed = samples[trim:]
            normal_pos = sum(trimmed) / len(trimmed) if trimmed else samples[-1]
        else:
            normal_pos = 0.5

        # Emitir señal de fin de calibración
        self.calibration_done.emit(normal_pos)

        # 3. Inicializar controlador
        self.controller = GameController(level_config, normal_pos)
        
        if self.level_name == "facil":
            sens_index = DEFAULT_SENSITIVITY_EASY
        else:
            sens_index = DEFAULT_SENSITIVITY_HARD
        self.controller.set_sensitivity(SENSITIVITY_PRESETS[sens_index]["offset"])

        # 4. Bucle principal
        prev_time = time.time()
        fps = 0.0

        while self._running and self.cap.isOpened():
            success, image = self.cap.read()
            if not success:
                time.sleep(0.01)
                continue

            image = cv2.flip(image, 1)
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # Procesar pose
            results = self.detector.process(rgb)
            self.detector.draw_landmarks(image, results)

            # Obtener posición y actualizar controlador
            pos_y = self.detector.get_position_y(results, use_shoulders)
            status_text, status_color, command = self.controller.update(pos_y)

            # Emitir acción al UI principal
            self.action_ready.emit(status_text, status_color, command)

            # Dibujar HUD (opcional en frame)
            cv2.rectangle(image, (0, 0), (CAMERA_WIDTH, 35), (0, 0, 0), -1)
            cv2.putText(image, status_text, (10, 22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

            self._draw_guides(image, pos_y)
            self._emit_frame(image)

            # FPS
            now = time.time()
            dt = now - prev_time
            if dt > 0:
                fps = 0.8 * fps + 0.2 * (1.0 / dt)
            prev_time = now
            self.fps_update.emit(fps)

            time.sleep(0.01)

        self._cleanup()

    def _draw_guides(self, image, current_y):
        if not self.controller: return
        import cv2
        h, w = image.shape[:2]
        jump_px = int(self.controller.jump_threshold * h)
        crouch_px = int(self.controller.crouch_threshold * h)

        # Línea SALTO
        for x in range(0, w, 18): 
            cv2.line(image, (x, jump_px), (min(x + 10, w), jump_px), (0, 255, 0), 1)
        cv2.putText(image, "^ SALTAR", (w - 85, jump_px - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)

        # Línea AGACHARSE
        for x in range(0, w, 18): 
            cv2.line(image, (x, crouch_px), (min(x + 10, w), crouch_px), (0, 0, 255), 1)
        cv2.putText(image, "v AGACHARSE", (w - 110, crouch_px + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)

        # Marcador
        if current_y is not None:
            cur_px = int(current_y * h)
            if cur_px < jump_px: color = (0, 255, 0)
            elif cur_px > crouch_px: color = (0, 0, 255)
            else: color = (0, 255, 255)
            cv2.line(image, (0, cur_px), (20, cur_px), color, 3)
            cv2.circle(image, (25, cur_px), 5, color, -1)

        # HUD de valores
        cv2.rectangle(image, (0, 0), (180, 45), (0, 0, 0), -1)
        cv2.putText(image, f"Salto (W/S): {self.controller.jump_threshold:.2f}", (10, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        cv2.putText(image, f"Agache (A/D): {self.controller.crouch_threshold:.2f}", (10, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)

    def _emit_frame(self, frame_bgr):
        """Convierte frame BGR de OpenCV a QPixmap y emite la señal."""
        rgb_image = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888).copy()
        pixmap = QPixmap.fromImage(q_img)
        self.frame_ready.emit(pixmap)

    def _cleanup(self):
        if self.controller:
            self.controller.release()
        if self.detector:
            self.detector.close()
        if self.cap:
            self.cap.release()

    def stop(self):
        """Detiene el bucle ordenadamente."""
        self._running = False
        self.wait()
