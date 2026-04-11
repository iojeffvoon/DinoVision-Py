"""
Módulo de detección de poses: calibración, suavizado y detección de acciones.
Encapsula toda la lógica de MediaPipe y el procesamiento de landmarks.
"""

import time
import collections
import mediapipe as mp
from src.core.config import SMOOTHING_WINDOW


class PoseDetector:
    """Wrapper ligero sobre MediaPipe Pose con suavizado y calibración."""

    def __init__(self, model_complexity=0, min_detection=0.6,
                 min_tracking=0.6, smooth=True):
        self._mp_pose = mp.solutions.pose
        self._mp_drawing = mp.solutions.drawing_utils
        self._pose = self._mp_pose.Pose(
            model_complexity=model_complexity,
            min_detection_confidence=min_detection,
            min_tracking_confidence=min_tracking,
            smooth_landmarks=smooth,
        )
        # Buffer circular para suavizar la posición Y
        self._buffer = collections.deque(maxlen=SMOOTHING_WINDOW)

    # ── Procesar un frame ─────────────────────────────────────────────
    def process(self, rgb_frame):
        """Procesa un frame RGB y retorna los resultados de MediaPipe."""
        rgb_frame.flags.writeable = False
        results = self._pose.process(rgb_frame)
        rgb_frame.flags.writeable = True
        return results

    # ── Dibujar landmarks ─────────────────────────────────────────────
    def draw_landmarks(self, image, results):
        """Dibuja el esqueleto sobre la imagen BGR."""
        if results.pose_landmarks:
            self._mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self._mp_pose.POSE_CONNECTIONS,
                self._mp_drawing.DrawingSpec(
                    color=(245, 117, 66), thickness=2, circle_radius=2),
                self._mp_drawing.DrawingSpec(
                    color=(245, 66, 230), thickness=2, circle_radius=2),
            )

    # ── Obtener posición Y combinada (nariz + hombros) ────────────────
    def get_position_y(self, results, use_shoulders=True):
        """
        Retorna la posición Y suavizada.
        Si use_shoulders=True, promedia nariz (peso 0.5) con hombros (peso 0.5)
        para una detección más robusta contra ruido de cabeza.
        Retorna None si no hay landmarks.
        """
        if not results.pose_landmarks:
            return None

        landmarks = results.pose_landmarks.landmark
        nose_y = landmarks[self._mp_pose.PoseLandmark.NOSE].y

        if use_shoulders:
            l_shoulder = landmarks[self._mp_pose.PoseLandmark.LEFT_SHOULDER]
            r_shoulder = landmarks[self._mp_pose.PoseLandmark.RIGHT_SHOULDER]
            # Solo usar hombros si tienen buena visibilidad
            if l_shoulder.visibility > 0.5 and r_shoulder.visibility > 0.5:
                shoulder_y = (l_shoulder.y + r_shoulder.y) / 2.0
                raw_y = 0.4 * nose_y + 0.6 * shoulder_y
            else:
                raw_y = nose_y
        else:
            raw_y = nose_y

        # Suavizar con media móvil
        self._buffer.append(raw_y)
        smoothed = sum(self._buffer) / len(self._buffer)
        return smoothed

    # ── Calibración ───────────────────────────────────────────────────
    def calibrate(self, cap, duration, use_shoulders=True, draw_callback=None):
        """
        Captura frames durante `duration` segundos y calcula la posición
        Y normal del usuario. Retorna el promedio o 0.5 como fallback.

        draw_callback(image, remaining_secs) se llama cada frame para
        que el main loop pueda dibujar lo que quiera durante calibración.
        """
        import cv2
        samples = []
        start = time.time()
        self._buffer.clear()

        while time.time() - start < duration:
            success, image = cap.read()
            if not success:
                cv2.waitKey(1)
                continue

            image = cv2.flip(image, 1)
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.process(rgb)

            pos_y = self.get_position_y(results, use_shoulders)
            if pos_y is not None:
                samples.append(pos_y)

            remaining = duration - int(time.time() - start)
            if draw_callback:
                draw_callback(image, remaining)

            cv2.imshow('Dino Cam Control', image)
            cv2.waitKey(1)

        # Limpiar buffer después de calibración
        self._buffer.clear()

        if samples:
            # Descartar el primer 20% (posible ruido inicial)
            trim = max(1, len(samples) // 5)
            trimmed = samples[trim:]
            return sum(trimmed) / len(trimmed) if trimmed else samples[-1]
        return 0.5

    # ── Limpieza ──────────────────────────────────────────────────────
    def close(self):
        """Libera recursos de MediaPipe."""
        self._pose.close()
