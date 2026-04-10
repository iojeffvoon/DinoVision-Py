# 🦕 Dino Cam Control

Controla el juego de **Chrome Dino** (el dinosaurio de Google Chrome) usando **movimientos reales de tu cuerpo** captados por la cámara web. ¡Salta y agáchate de verdad para esquivar obstáculos!

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Cómo Jugar](#-cómo-jugar)
- [Niveles de Dificultad](#-niveles-de-dificultad)
- [Ajustar Sensibilidad](#-ajustar-sensibilidad)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Solución de Problemas](#-solución-de-problemas)
- [Notas Técnicas](#-notas-técnicas)
- [Créditos](#-créditos)

---

## ✨ Características

- 🎥 **Control por cámara web** — Usa MediaPipe Pose para detectar tu cuerpo en tiempo real
- 🏃 **Calibración automática** — Se adapta a tu altura y posición
- 🎮 **2 niveles de dificultad** — Fácil y Difícil con diferentes mecánicas
- 📍 **Guías visuales** — Líneas en pantalla que muestran hasta dónde agacharte/saltar
- 🎚 **5 presets de sensibilidad** — Cambiables en vivo con teclas 1-5
- ⚡ **Baja latencia** — Cámara con hilo dedicado + teclado via ctypes (~65ms total)
- 🔇 **Suavizado de movimiento** — Filtra ruido para evitar acciones accidentales
- 🦴 **Detección con hombros** — Usa nariz + hombros para mayor precisión

---

## 📦 Requisitos

| Componente        | Versión               |
|-------------------|-----------------------|
| **Python**        | 3.11 (obligatorio)    |
| **opencv-python** | 4.8+                  |
| **mediapipe**     | 0.10.14               |
| **Sistema**       | Windows 10/11         |

> ⚠️ **Importante:** MediaPipe **no** funciona con Python 3.12+. Usa **exactamente Python 3.11**.

### Hardware

- Una **cámara web** funcional (integrada o USB)
- Espacio para que la cámara te vea de **cintura para arriba**

---

## 🚀 Instalación

### Opción A: Un solo clic (recomendada)

1. Descarga o clona el proyecto:
   ```bash
   git clone https://github.com/iovargasjeff/DinoVision-Py.git
   ```
2. Haz **doble-clic** en `setup.bat`
3. Espera a que termine (≈ 1-2 minutos)
4. ¡Listo! Haz doble-clic en `play.bat` para jugar

> **Requisito:** Necesitas [Python 3.11](https://www.python.org/downloads/release/python-3119/) instalado.
> Al instalarlo marca **"Add Python to PATH"**.

### Opción B: Manual (terminal)

```bash
git clone https://github.com/iovargasjeff/DinoVision-Py.git
cd Dino_YT
py -3.11 -m venv venv_dino
venv_dino\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 🎯 Cómo Jugar

### 1. Abrir Chrome Dino

Ve a `chrome://dino` en Google Chrome (o desconecta internet y presiona espacio).

### 2. Iniciar el programa

```bash
# Doble-clic en los archivos .bat:
play.bat              # Modo fácil
play_dificil.bat      # Modo difícil

# O desde terminal:
venv_dino\Scripts\python.exe main.py
venv_dino\Scripts\python.exe main.py --nivel dificil
```

### 3. Calibración (3 segundos)

1. Párate normalmente frente a la cámara
2. No te muevas durante 3 segundos
3. Verás las líneas guía aparecer en la ventana

### 4. Controles durante el juego

| Tecla | Acción |
|-------|--------|
| **1-5** | Cambiar sensibilidad (1=mínima, 5=máxima) |
| **R** | Recalibrar sin cerrar el programa |
| **ESC** | Salir |

### 5. Guías visuales

En la ventana de la cámara verás:
- **Línea verde punteada** = umbral de salto (sube por encima de esta línea)
- **Línea roja punteada** = umbral de agacharse (baja por debajo de esta línea)
- **Bolita de color** = tu posición actual
- **Barra inferior** = preset de sensibilidad actual

---

## 🎚 Niveles de Dificultad

### 🟢 Fácil (`play.bat`)

| Acción        | Cómo hacerlo                                   |
|---------------|------------------------------------------------|
| **Saltar**    | Agáchate y sube rápido (movimiento de impulso) |
| **Agacharse** | Agáchate y mantente abajo                      |
| **Correr**    | Párate normalmente                             |

### 🔴 Difícil (`play_dificil.bat`)

| Acción        | Cómo hacerlo                                 |
|---------------|----------------------------------------------|
| **Saltar**    | Salta o ponte de puntitas (sube tu cuerpo)   |
| **Agacharse** | Agáchate y mantente abajo                    |
| **Correr**    | Párate normalmente                           |

---

## ⚙️ Ajustar Sensibilidad

### En vivo (teclas 1-5)

Durante el juego, presiona las teclas **1 a 5** en la ventana de la cámara:

| Tecla | Nombre   | Offset | Movimiento necesario |
|-------|----------|--------|---------------------|
| 1     | Mínimo   | 0.03   | Casi nada           |
| 2     | Bajo     | 0.05   | Poco                |
| 3     | Normal   | 0.07   | Moderado (default)  |
| 4     | Amplio   | 0.10   | Bastante            |
| 5     | Extremo  | 0.14   | Mucho               |

### Modificar en el código

Si necesitas ajustar los valores, edita el archivo **`config.py`**:

```python
# ── Línea ~66: Presets de sensibilidad ──
SENSITIVITY_PRESETS = [
    {"name": "Minimo",   "offset": 0.03},   # ← Cambia estos números
    {"name": "Bajo",     "offset": 0.05},
    {"name": "Normal",   "offset": 0.07},   # ← Menor = más sensible
    {"name": "Amplio",   "offset": 0.10},   # ← Mayor = necesitas más movimiento
    {"name": "Extremo",  "offset": 0.14},
]
```

**¿Qué es el offset?** Es la distancia (en coordenadas normalizadas 0-1) que debes mover tu cuerpo desde tu posición calibrada para activar salto/agacharse.

- Si **se activa sin querer** → **sube** el offset (ej: 0.07 → 0.10)
- Si **no detecta tus movimientos** → **baja** el offset (ej: 0.07 → 0.04)

### Otros ajustes en `config.py`

```python
CAMERA_INDEX = 0         # Cambiar si tienes múltiples cámaras (0, 1, 2...)
CAMERA_WIDTH = 320       # Resolución (menor = más FPS)
CAMERA_HEIGHT = 240
SMOOTHING_WINDOW = 3     # Frames de suavizado (menor = más rápido, mayor = más estable)
```

---

## 📁 Estructura del Proyecto

```
Dino_YT/
├── main.py              # Punto de entrada, bucle de juego, HUD
├── config.py            # ⚙️ Configuración y parámetros ajustables
├── detector.py          # Detección de poses con MediaPipe + suavizado
├── controller.py        # Máquina de estados + envío de teclas
├── camera.py            # Captura de cámara con hilo dedicado
├── keyboard_input.py    # Teclado de baja latencia (ctypes Win32)
├── requirements.txt     # Dependencias de Python
├── setup.bat            # 🖱️ Instalación automática (doble-clic)
├── play.bat             # 🖱️ Jugar modo fácil (doble-clic)
├── play_dificil.bat     # 🖱️ Jugar modo difícil (doble-clic)
├── .gitignore           # Archivos ignorados por Git
└── README.md            # Este archivo
```

| Archivo              | Responsabilidad                                       |
|----------------------|-------------------------------------------------------|
| `main.py`            | Orquesta todo: cámara → detección → control → display |
| `config.py`          | **Todos los valores ajustables** (sensibilidad, cámara, etc.) |
| `detector.py`        | Wrapper de MediaPipe con suavizado y calibración      |
| `controller.py`      | Máquina de estados + envío de teclas via ctypes        |
| `camera.py`          | Hilo Producer que siempre tiene el frame más reciente  |
| `keyboard_input.py`  | Envío de teclas al OS en microsegundos (Win32 API)     |

---

## 🔧 Solución de Problemas

### "No se pudo abrir la cámara"

- Verifica que tu cámara no esté en uso por otra aplicación
- Cambia `CAMERA_INDEX` en `config.py` (prueba 0, 1, 2...)

### "Salta sin que yo salte" / Las líneas están muy juntas

- Presiona **4** o **5** en la ventana para más separación
- Presiona **R** para recalibrar tu posición
- Edita los offsets en `config.py` → `SENSITIVITY_PRESETS`

### "No detecta mis movimientos"

- Asegúrate de que la cámara te vea de **cintura para arriba**
- Mejora la iluminación (evita contraluces)
- Presiona **1** o **2** en la ventana para más sensibilidad

### "MediaPipe no se instala"

- Usa **Python 3.11**. No funciona con 3.12 o 3.13
- Ejecuta `setup.bat` que crea el entorno correcto automáticamente

### "Error de numpy" o "incompatible platform"

- Tienes un venv creado con la versión de Python incorrecta
- Borra la carpeta `venv_dino` y ejecuta `setup.bat` de nuevo

### El programa se siente lento

- `SMOOTHING_WINDOW = 3` en `config.py` (ya optimizado por defecto)
- Cierra otras apps que usen la cámara
- Verifica que el FPS en la ventana sea >15

---

## 📝 Notas Técnicas

### ¿Por qué nariz + hombros?

Solo la nariz es muy ruidosa — pequeños movimientos de cabeza se interpretan como saltos. Al combinar nariz (40%) + hombros (60%), la señal refleja el movimiento real del torso.

### ¿Cómo funciona el hilo de la cámara?

```
[Hilo Captura]              [Hilo Principal]
    │                            │
    ├─ lee frame ──┐ (descarta)  │
    ├─ lee frame ──┤             │
    └─ lee frame ──┴──► read() → MediaPipe → Controller → Win32 keybd_event
                                 │                            │
                            (más reciente)              (~microsegundos)
```

### ¿Por qué ctypes en vez de pyautogui?

PyAutoGUI agrega ~10-50ms por pulsación. `keybd_event` de Win32 API ejecuta en microsegundos. En un juego donde milisegundos importan, esta diferencia es crítica.

---

## 🙌 Créditos

- [MediaPipe](https://mediapipe.dev/) — Framework de Google para detección de poses
- [OpenCV](https://opencv.org/) — Biblioteca de visión por computadora
- [Chrome Dino](https://chromedino.com/) — ¡El juego del dinosaurio de Google Chrome!

---

**¡Diviértete y haz algo de ejercicio mientras juegas!** 🏃‍♂️🦕
