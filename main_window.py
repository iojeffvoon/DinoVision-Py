import sys
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QStackedWidget, QSplitter
)
from PyQt6.QtCore import Qt, QUrl, QUrlQuery, QSettings, QTimer
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtGui import QPixmap

from config import LEVELS
from camera_thread import CameraThread

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DinoVision 2.0")
        self.resize(1000, 700)
        
        self.settings = QSettings("DinoVision", "Config")
        self.camera_thread = None
        self.current_level = None

        # ── Configurar QStackedWidget ──
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        # 1. Pantalla de Menú
        self.menu_widget = QWidget()
        self._setup_menu_ui()
        self.stacked_widget.addWidget(self.menu_widget)

        # 2. Pantalla de Calibración
        self.calib_widget = QWidget()
        self._setup_calib_ui()
        self.stacked_widget.addWidget(self.calib_widget)

        # 3. Pantalla de Juego
        self.game_widget = QWidget()
        self._setup_game_ui()
        self.stacked_widget.addWidget(self.game_widget)
        
        # Timer para consultar el Score al frontend
        self.score_timer = QTimer(self)
        self.score_timer.timeout.connect(self.fetch_score)

    def _setup_menu_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("DINO VISION 2.0")
        title.setStyleSheet("font-size: 32px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Leer configuración para saber último nivel
        last_level = self.settings.value("last_level", "facil")

        btn_facil = QPushButton("Modo Fácil")
        btn_facil.setFixedSize(200, 50)
        # Resaltado visual si fue el último
        facil_style = "font-size: 18px;" + (" font-weight: bold; border: 2px solid #00ff00;" if last_level == "facil" else "")
        btn_facil.setStyleSheet(facil_style)
        btn_facil.clicked.connect(lambda: self.start_game("facil"))
        layout.addWidget(btn_facil, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_dificil = QPushButton("Modo Difícil")
        btn_dificil.setFixedSize(200, 50)
        dificil_style = "font-size: 18px; margin-top: 10px;" + (" font-weight: bold; border: 2px solid #00ff00;" if last_level == "dificil" else "")
        btn_dificil.setStyleSheet(dificil_style)
        btn_dificil.clicked.connect(lambda: self.start_game("dificil"))
        layout.addWidget(btn_dificil, alignment=Qt.AlignmentFlag.AlignCenter)

        self.menu_widget.setLayout(layout)

    def _setup_calib_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.calib_label = QLabel()
        self.calib_label.setFixedSize(640, 480)
        self.calib_label.setStyleSheet("background-color: black;")
        self.calib_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(self.calib_label)
        self.calib_widget.setLayout(layout)

    def _setup_game_ui(self):
        layout = QVBoxLayout(self.game_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Panel Izquierdo: WebEngine
        self.web_view = QWebEngineView()
        splitter.addWidget(self.web_view)

        # Panel Derecho: Cámara y Datos
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        self.cam_label = QLabel()
        self.cam_label.setFixedSize(320, 240)
        self.cam_label.setStyleSheet("background-color: black;")
        right_layout.addWidget(self.cam_label)

        self.fps_label = QLabel("FPS: 0")
        self.fps_label.setStyleSheet("font-size: 16px; padding: 10px;")
        self.fps_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        right_layout.addWidget(self.fps_label)

        self.state_label = QLabel("Estado: Esperando...")
        self.state_label.setStyleSheet("font-size: 16px; padding: 10px;")
        self.state_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        right_layout.addWidget(self.state_label)
        
        self.score_label = QLabel("Score: 0")
        self.score_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #00ffcc; padding: 10px;")
        self.score_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        right_layout.addWidget(self.score_label)
        
        right_layout.addStretch()
        splitter.addWidget(right_panel)

        # Proporciones (ej: 700px juego, 300px cámara)
        splitter.setSizes([700, 300])
        layout.addWidget(splitter)

    # ── Lógica de Transiciones y Slots ──

    def start_game(self, level_name):
        self.current_level = level_name
        self.settings.setValue("last_level", level_name)
        
        self.stacked_widget.setCurrentWidget(self.calib_widget)
        
        # Iniciar cámara en hilo separado
        self.camera_thread = CameraThread(level_name)
        self.camera_thread.frame_ready.connect(self.on_frame)
        self.camera_thread.calibration_done.connect(self.on_calibration_done)
        self.camera_thread.action_ready.connect(self.on_action)
        self.camera_thread.fps_update.connect(self.on_fps_update)
        self.camera_thread.start()

    def on_frame(self, pixmap: QPixmap):
        """Muestra el frame según la pantalla actual."""
        if self.stacked_widget.currentWidget() == self.calib_widget:
            self.calib_label.setPixmap(pixmap.scaled(self.calib_label.size(), Qt.AspectRatioMode.KeepAspectRatio))
        elif self.stacked_widget.currentWidget() == self.game_widget:
            self.cam_label.setPixmap(pixmap)

    def on_calibration_done(self, normal_pos: float):
        """Se activa al terminar la calibración."""
        self.stacked_widget.setCurrentWidget(self.game_widget)
        
        # Cargar el HTML local usando ruta segura para PyInstaller (sys._MEIPASS)
        base_dir = sys._MEIPASS if getattr(sys, 'frozen', False) else os.path.dirname(__file__)
        html_path = os.path.abspath(os.path.join(base_dir, "web", "index.html"))
        
        config = LEVELS[self.current_level]
        
        url = QUrl.fromLocalFile(html_path)
        query = QUrlQuery()
        query.addQueryItem("speed", str(config.get("game_speed", 5.0)))
        query.addQueryItem("accel", str(config.get("game_accel", 0.001)))
        query.addQueryItem("gapMin", str(config.get("game_gap_min", 120)))
        query.addQueryItem("gapMax", str(config.get("game_gap_max", 300)))
        
        url.setQuery(query)
        self.web_view.load(url)
        
        # Iniciar polling del score
        self.score_timer.start(500)

    def fetch_score(self):
        """Consulta asincrónicamente el score al contenedor JS"""
        self.web_view.page().runJavaScript("window.dinoGetScore ? window.dinoGetScore() : 0", self.update_score_ui)

    def update_score_ui(self, score):
        """Callback del runJavaScript con el score"""
        self.score_label.setText(f"Score: {score}")

    def on_action(self, status_text: str, status_color: tuple, command: str):
        # Actualizar UI lateral con el código de color y texto de estado
        b, g, r = status_color
        color_hex = f"#{r:02x}{g:02x}{b:02x}"
        self.state_label.setText(f"Estado: <font color='{color_hex}'>{status_text}</font>")

        # Comunicarse con el JS usando runJavaScript
        if command == "JUMP":
            self.web_view.page().runJavaScript("window.dinoJump();")
        elif command == "CROUCH":
            self.web_view.page().runJavaScript("window.dinoCrouch(true);")
        elif command == "RELEASE":
            self.web_view.page().runJavaScript("window.dinoCrouch(false);")

    def on_fps_update(self, fps: float):
        """Actualizar el texto de FPS sin sobreescribir el estado visual."""
        self.fps_label.setText(f"FPS: {fps:.0f}")

    def closeEvent(self, event):
        """Implementa de forma segura el limpiado de recursos antes de cerrar."""
        self.score_timer.stop()
        if self.camera_thread and self.camera_thread.isRunning():
            self.camera_thread.stop()
        event.accept()

    def keyPressEvent(self, event):
        if self.camera_thread and self.camera_thread.controller:
            ctrl = self.camera_thread.controller
            
            # Flechas Arriba/Abajo modifican salto
            if event.key() == Qt.Key.Key_Up:
                ctrl.adjust_jump(-0.01)
            elif event.key() == Qt.Key.Key_Down:
                ctrl.adjust_jump(0.01)
                
            # Flechas Izquierda/Derecha modifican agacharse
            elif event.key() == Qt.Key.Key_Left:
                ctrl.adjust_crouch(-0.01)
            elif event.key() == Qt.Key.Key_Right:
                ctrl.adjust_crouch(0.01)
                
            # Restringir límites para que las líneas no se cruzan o salgan de pantalla
            ctrl._jump_threshold = max(0.05, min(ctrl._jump_threshold, 0.95))
            ctrl._crouch_threshold = max(0.05, min(ctrl._crouch_threshold, 0.95))
            if ctrl._jump_threshold > ctrl._crouch_threshold - 0.05:
                ctrl._jump_threshold = ctrl._crouch_threshold - 0.05
                
        super().keyPressEvent(event)
