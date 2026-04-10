"""
Módulo de captura de cámara con hilo dedicado (Producer).
Elimina el buffering de OpenCV leyendo frames continuamente en segundo plano,
garantizando que el hilo principal (Consumer) siempre procese el frame más reciente.

Latencia eliminada: ~30-100ms del buffer interno de OpenCV.
"""

import time
import threading
import cv2


class CameraCapture:
    """Captura de cámara en hilo separado para latencia mínima."""

    def __init__(self, index=0, width=320, height=240, fps=30):
        # Backend por defecto (mejor compatibilidad de resolución/FOV)
        self._cap = cv2.VideoCapture(index)
        if not self._cap.isOpened():
            # Fallback a DirectShow si el default falla
            self._cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self._cap.set(cv2.CAP_PROP_FPS, fps)

        # Minimizar el buffer interno de OpenCV (1 frame)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        self._frame = None
        self._lock = threading.Lock()
        self._running = False
        self._thread = None

    def start(self):
        """Inicia el hilo de captura en segundo plano."""
        if not self._cap.isOpened():
            return self
        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

        # Esperar al primer frame para evitar None en calibración
        deadline = time.time() + 3.0
        while self._frame is None and time.time() < deadline:
            time.sleep(0.01)
        return self

    def _capture_loop(self):
        """Lee frames continuamente, descartando los antiguos (Producer)."""
        while self._running:
            ret, frame = self._cap.read()
            if ret:
                with self._lock:
                    self._frame = frame
            # No sleep — queremos vaciar el buffer lo más rápido posible

    def read(self):
        """Retorna copia del frame más reciente (siempre disponible tras start)."""
        with self._lock:
            if self._frame is not None:
                return True, self._frame.copy()
            return False, None

    def isOpened(self):
        """Verifica si la cámara está abierta."""
        return self._cap.isOpened()

    def release(self):
        """Detiene el hilo y libera la cámara."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._cap.release()

    # Proxies para compatibilidad con cv2.VideoCapture
    def get(self, prop):
        return self._cap.get(prop)

    def set(self, prop, value):
        return self._cap.set(prop, value)
