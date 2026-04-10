# 🦕 Dino Cam Control

Controla el juego de **Chrome Dino** (el dinosaurio de Google Chrome) usando **movimientos reales de tu cuerpo** captados por la cámara web. ¡Salta y agáchate de verdad para esquivar obstáculos!

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Cómo Usarlo](#-cómo-usarlo)
- [Niveles de Dificultad](#-niveles-de-dificultad)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Configuración Avanzada](#-configuración-avanzada)
- [Solución de Problemas](#-solución-de-problemas)
- [Créditos](#-créditos)

---

## ✨ Características

- 🎥 **Control por cámara web** — Usa MediaPipe Pose para detectar tu cuerpo en tiempo real.
- 🏃 **Calibración automática** — Se adapta a tu altura y posición.
- 🎮 **2 niveles de dificultad** — Fácil y Difícil con diferentes mecánicas.
- 📊 **HUD en tiempo real** — Muestra tu estado actual, nivel y FPS.
- 🔇 **Suavizado de movimiento** — Filtra ruido para evitar saltos/agachadas accidentales.
- ⏱ **Sistema de cooldown** — Previene acciones repetidas por temblor o ruido.
- 🦴 **Detección con hombros** — Usa nariz + hombros para mayor precisión.

---

## 📦 Requisitos

| Componente        | Versión mínima |
|-------------------|----------------|
| **Python**        | 3.9 – 3.11 (recomendado 3.11) |
| **opencv-python** | 4.8+           |
| **mediapipe**     | 0.10+          |
| **pyautogui**     | 0.9.54+        |

> ⚠️ **Nota:** MediaPipe **no** es compatible con Python 3.13+. Usa Python 3.11 para la mejor compatibilidad.

### Hardware

- Una **cámara web** funcional (integrada en laptop o USB).
- Espacio suficiente para que la cámara te vea de **cintura para arriba**.

---

## 🚀 Instalación

### 1. Clonar o descargar el proyecto

```bash
git clone <URL_DEL_REPOSITORIO>
cd Dino_YT
```

### 2. Crear un entorno virtual (recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## 🎯 Cómo Usarlo

### Paso 1: Abrir Chrome Dino

Abre Google Chrome y ve a `chrome://dino` (o desconecta tu internet y presiona la barra espaciadora en la pantalla de "no hay conexión").

### Paso 2: Ejecutar el programa

```bash
# Modo fácil (predeterminado)
python main.py

# Modo difícil
python main.py --nivel dificil

# Ver ayuda
python main.py --help
```

### Paso 3: Calibración

1. Al iniciar, el programa te pedirá que te **pares normalmente** frente a la cámara.
2. Mantente quieto durante **3 segundos** mientras se calibra tu posición.
3. Una vez calibrado, verás los umbrales calculados en la terminal.

### Paso 4: ¡A Jugar!

1. Haz clic en la ventana del Chrome Dino para que tenga el foco.
2. ¡Mueve tu cuerpo para controlar al dinosaurio!
3. Presiona **ESC** en la ventana de la cámara para salir.

---

## 🎚 Niveles de Dificultad

### 🟢 Fácil (`--nivel facil`)

| Acción          | Cómo hacerlo                                     |
|-----------------|--------------------------------------------------|
| **Saltar**      | Agáchate y sube rápido (movimiento de impulso)   |
| **Agacharse**   | Agáchate y mantente abajo                        |
| **Correr**      | Párate normalmente                               |

- Los umbrales son más sensibles (menos movimiento necesario).
- Usa detección combinada de nariz + hombros para mayor estabilidad.
- **Mejor para**: principiantes o espacios reducidos.

### 🔴 Difícil (`--nivel dificil`)

| Acción          | Cómo hacerlo                                     |
|-----------------|--------------------------------------------------|
| **Saltar**      | Salta o ponte de puntitas (sube tu cuerpo)       |
| **Agacharse**   | Agáchate y mantente abajo                        |
| **Correr**      | Párate normalmente                               |

- Necesitas mayor movimiento corporal para activar las acciones.
- El salto se dispara al elevar tu cuerpo por encima del umbral.
- **Mejor para**: jugadores con espacio o que buscan más ejercicio.

---

## 📁 Estructura del Proyecto

```
Dino_YT/
├── main.py            # Punto de entrada principal
├── config.py          # Configuración y parámetros ajustables
├── detector.py        # Detección de poses con MediaPipe
├── controller.py      # Control de teclas y lógica de juego
├── requirements.txt   # Dependencias de Python
├── .gitignore         # Archivos ignorados por Git
├── README.md          # Este archivo
└── dino_cam.py        # Script original (deprecated, usar main.py)
```

| Archivo           | Responsabilidad                                    |
|-------------------|----------------------------------------------------|
| `main.py`         | Orquesta todo: cámara, calibración, bucle de juego |
| `config.py`       | Todas las constantes y parámetros ajustables       |
| `detector.py`     | Wrapper de MediaPipe con suavizado y calibración   |
| `controller.py`   | Máquina de estados + envío de teclas a pyautogui   |

---

## ⚙️ Configuración Avanzada

Todas las configuraciones están en `config.py`. Puedes ajustar:

### Cámara

```python
CAMERA_WIDTH = 320      # Resolución baja = más FPS
CAMERA_HEIGHT = 240
CAMERA_FPS = 30
```

### Sensibilidad

```python
SMOOTHING_WINDOW = 5    # Más alto = más estable pero menos responsivo
JUMP_COOLDOWN = 0.4     # Segundos entre saltos (evita saltos dobles)
CROUCH_COOLDOWN = 0.2   # Segundos entre agachadas
```

### Umbrales por nivel

```python
LEVELS = {
    "facil": {
        "jump_offset": 0.07,    # Menor = más sensible al salto
        "crouch_offset": 0.07,  # Menor = más sensible al agacharse
        ...
    },
    "dificil": {
        "jump_offset": 0.10,    # Mayor = necesitas más movimiento
        "crouch_offset": 0.10,
        ...
    },
}
```

> 💡 **Tip:** Si el programa detecta saltos cuando no deberías estar saltando, **aumenta** el `jump_offset`. Si no detecta tus saltos, **disminúyelo**.

---

## 🔧 Solución de Problemas

### "No se pudo abrir la cámara"

- Verifica que tu cámara no esté siendo usada por otra aplicación.
- Si tienes múltiples cámaras, cambia `CAMERA_INDEX` en `config.py` (prueba 0, 1, 2...).

### "Salta sin que yo salte"

- Intenta recalibrar (reinicia el programa).
- Aumenta `jump_offset` en `config.py`.
- Aumenta `SMOOTHING_WINDOW` para más filtrado.
- Asegúrate de tener buena iluminación.

### "No detecta mis movimientos"

- Asegúrate de que la cámara te vea de **cintura para arriba**.
- Mejora la iluminación del ambiente (evita contraluces).
- Reduce `jump_offset` o `crouch_offset` en `config.py`.

### "MediaPipe no se instala"

- Usa Python 3.11. MediaPipe no soporta 3.13+.
- Crea un entorno virtual específico:
  ```bash
  py -3.11 -m venv venv
  venv\Scripts\activate
  pip install -r requirements.txt
  ```

### El programa se siente lento

- Reduce `CAMERA_WIDTH` / `CAMERA_HEIGHT` en `config.py`.
- Asegúrate de que `POSE_MODEL_COMPLEXITY` sea `0` (lite).
- Cierra otras aplicaciones que usen la cámara.

---

## 📝 Notas Técnicas

### ¿Por qué nariz + hombros?

La detección solo con la nariz es muy ruidosa — pequeños movimientos de cabeza se interpretan como saltos. Al combinar la nariz (40%) con el promedio de los hombros (60%), obtenemos una señal mucho más estable que refleja el movimiento real del torso.

### ¿Cómo funciona el suavizado?

Se usa una **media móvil** de los últimos N frames (configurable con `SMOOTHING_WINDOW`). Esto elimina los picos de ruido sin agregar demasiado retardo.

### ¿Qué es el cooldown?

Después de enviar una tecla de salto, se ignoran nuevos saltos durante `JUMP_COOLDOWN` segundos. Esto evita que un solo salto real se convierta en múltiples pulsaciones de tecla.

---

## 🙌 Créditos

- [MediaPipe](https://mediapipe.dev/) — Framework de Google para detección de poses.
- [OpenCV](https://opencv.org/) — Biblioteca de visión por computadora.
- [PyAutoGUI](https://pyautogui.readthedocs.io/) — Automatización de teclado.
- [Chrome Dino](https://chromedino.com/) — ¡El juego del dinosaurio de Google Chrome!

---

**¡Diviértete y haz algo de ejercicio mientras juegas!** 🏃‍♂️🦕
