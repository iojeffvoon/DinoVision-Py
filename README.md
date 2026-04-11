# 🦕 DinoVision 2.0 (Dino Cam Control)

DinoVision es una aplicación interactiva que integra el clásico juego **Chrome Dino** con visión por computadora. A través de la detección corporal basada en MediaPipe, el usuario controla las acciones del dinosaurio saltando y agachándose físicamente frente a la cámara web.



## ⚡ Guía Rápida de Uso

Para instalar y probar la aplicación de forma inmediata en entornos **Windows**, siga estos pasos:

1. **Instalación de Dependencias (`setup.bat`)**
   - Ejecute el archivo `setup.bat`. Este script automatiza la configuración de un entorno virtual y la instalación de todas las dependencias necesarias (`PyQt6`, `opencv-python`, `mediapipe`).
   - *Nota:* Es indispensable tener [Python 3.11](https://www.python.org/downloads/release/python-3119/) instalado en su sistema.
   
2. **Ejecución del Juego (`play.bat`)**
   - Inicie la aplicación haciendo doble clic en `play.bat`. Se abrirá la interfaz gráfica principal. Tras seleccionar la dificultad, el sistema se calibrará automáticamente.

---

## 🕹️ Características Principales

- **WebEngine Embebido**: No requiere usar un navegador externo. El juego funciona integrado a la UI de escritorio usando el módulo nativo `QtWebEngine`.
- **Progresión de Niveles**: Escalado de dificultad (Modo Fácil, Normal, Difícil) con algoritmos de velocidad y aparición de obstáculos dinámicos inyectados desde Python hacia el entorno JS.
- **Calibración y Seguimiento Realista**: Identifica alturas a través de trazado de Pose (Nariz + Hombros).
- **Control Háptico de Referencias**: Permite readaptar los márgenes de detección en vivo durante el juego mediante atajos de teclado:
  - **`W / S`**: Aumenta/Reduce el umbral de reconocimiento de salto (Línea central superior).
  - **`A / D`**: Aumenta/Reduce el umbral de reconocimiento de agachado (Línea central inferior).

---

## 📚 Arquitectura y Diseño Estructural

El proyecto implementa un estricto patrón de diseño modular en capas que separa a la interfaz gráfica, el modelo de visión inteligente y las decisiones lógicas para salvaguardar un código escalable y fácil de mantener. Todo el núcleo funcional se encuentra centralizado en `src/`.

```text
DinoVision-Py/
├── README.md                # Documentación del proyecto
├── requirements.txt         # Dependencias Python
├── setup.bat                # Inicializador de entorno (Instalación)
├── play.bat                 # Lanzador principal (Uso diario)
│
├── media/                   # Recursos visuales (Demos, capturas)
│
├── scripts/                 # Herramientas de despliegue
│   ├── build.bat            # Auto-compilador pyinstaller
│   └── build.spec           # Especificaciones de ejecutable
│
└── src/                     # Código fuente de aplicación
    ├── main.py              # Punto de entrada
    ├── core/                # Configuración, Constantes y Flags Globales
    │   └── config.py        
    ├── gui/                 # Gestión de Ventanas y Views (PyQt6)
    │   └── main_window.py   
    ├── logic/               # Patrones de control abstractos y mecánicas
    │   └── controller.py    
    └── vision/              # Captura asíncrona y Computer Vision
        ├── camera.py        
        ├── camera_thread.py 
        └── detector.py      
```

### Notas de Ingeniería:
- **`gui/`:** Administra la vista usando componentes de `PyQt6` (especialmente el `QStackedWidget`), actuando como host para el entorno Web y consumiendo los streams de cámara sin bloqueo en hilo principal.
- **`vision/`:** Usa la CPU eficientemente procesando la cámara y la inferencia de MediaPipe en paralelo mediante `QThread` (Producer).
- **`logic/`:** Emite eventos y *triggers* virtuales que simulan eventos OS a través de comunicación JS, descartando la dependencia de librerías agresivas del sistema (como pyautogui) y reduciendo el input-lag casi a cero.

> 🛠 Si desea empaquetar la aplicación en un artefacto portable `.exe` para distribución a usuarios que no posean Python instalado, ejecute `build.bat` dentro del directorio `scripts/`. El compilado resultante aparecerá en un nuevo directorio local llamado `dist/`.

---

## 💻 Tecnologías Usadas

- **Python 3.11**: Lenguaje de programación principal.
- **PyQt6 & QtWebEngine**: Renderizado de la interfaz gráfica de usuario (GUI) y embebido nativo del navegador web.
- **MediaPipe Pose**: Detección avanzada y tracking de poses corporales del usuario en entorno local.
- **OpenCV (cv2)**: Procesamiento de imágenes, control y optimización del feed de la cámara en tiempo real.
- **JavaScript & DOM Native Events**: Para inyectar la lógica de controles y alterar la dificultad del juego original en base a la calibración del usuario.
