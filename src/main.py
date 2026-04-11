import sys
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow

QSS = """
QMainWindow {
    background-color: #0a0a0f;
}
QWidget {
    color: #e8e6f0;
}
QPushButton {
    background-color: #1a1a24;
    border: 1px solid #3a3a4d;
    border-radius: 8px;
    padding: 10px;
}
QPushButton:hover {
    background-color: #2a2a38;
}
QPushButton:pressed {
    background-color: #101018;
}
QLabel {
    color: #e8e6f0;
}
"""

def main():
    app = QApplication(sys.argv)
    
    app.setStyle("Fusion")
    app.setStyleSheet(QSS)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
