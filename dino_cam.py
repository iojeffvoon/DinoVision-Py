import cv2
import mediapipe as mp
import pyautogui
import time

# Desactivar la pausa de seguridad de pyautogui
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

# Configuración de MediaPipe
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
pose = mp_pose.Pose(
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    smooth_landmarks=True
)

# Cámara a resolución baja para mejor FPS
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
cap.set(cv2.CAP_PROP_FPS, 30)

# ── FASE DE CALIBRACIÓN ──────────────────────────────────────────────
# Detecta tu posición "normal" parado durante 3 segundos
print("=" * 50)
print("  CALIBRANDO... Párate normalmente frente a la cámara")
print("  Tienes 3 segundos...")
print("=" * 50)

calibracion_muestras = []
inicio_calibracion = time.time()

while time.time() - inicio_calibracion < 3:
    success, image = cap.read()
    if not success:
        continue

    image = cv2.flip(image, 1)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb.flags.writeable = False
    results = pose.process(rgb)

    if results.pose_landmarks:
        nariz_y = results.pose_landmarks.landmark[0].y
        calibracion_muestras.append(nariz_y)

    # Mostrar countdown
    restante = 3 - int(time.time() - inicio_calibracion)
    cv2.putText(image, f"Calibrando... {restante}s", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.putText(image, "Parate normalmente", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.imshow('Dino Cam Control', image)
    cv2.waitKey(1)

if len(calibracion_muestras) > 0:
    posicion_normal = sum(calibracion_muestras) / len(calibracion_muestras)
else:
    posicion_normal = 0.5  # Valor por defecto

# Los umbrales se calculan relativos a TU posición normal
# Saltar = nariz sube (Y baja) → se activa al subir 15% respecto a lo normal
# Sentadilla = nariz baja (Y sube) → se activa al bajar 15% respecto a lo normal
UMBRAL_SALTO = posicion_normal - 0.10      # Nariz está MÁS ARRIBA que lo normal
UMBRAL_AGACHARSE = posicion_normal + 0.10  # Nariz está MÁS ABAJO que lo normal

print(f"\n✅ Calibración completa!")
print(f"   Posición normal de nariz: {posicion_normal:.3f}")
print(f"   Umbral salto (arriba de): {UMBRAL_SALTO:.3f}")
print(f"   Umbral agacharse (abajo de): {UMBRAL_AGACHARSE:.3f}")
print(f"\n🎮 ¡A jugar! Presiona ESC en la ventana para salir.")
print(f"   PARATE RECTO → Salta (↑)")
print(f"   HAZ SENTADILLA → Agacharse (↓)")

# ── JUEGO ─────────────────────────────────────────────────────────────
estado_anterior = "normal"

while cap.isOpened():
    success, image = cap.read()
    if not success:
        break

    image = cv2.flip(image, 1)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb.flags.writeable = False
    results = pose.process(rgb)
    rgb.flags.writeable = True

    # Color de fondo del indicador
    color_estado = (100, 100, 100)
    texto_estado = "CORRIENDO"

    if results.pose_landmarks:
        mp_drawing.draw_landmarks(
            image,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS,
            mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
            mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
        )

        nariz_y = results.pose_landmarks.landmark[0].y

        # ── Detectar SALTO (pararse recto / ponerse de puntitas) ──
        if nariz_y < UMBRAL_SALTO:
            if estado_anterior != "salto":
                pyautogui.press('up')
                estado_anterior = "salto"
            texto_estado = "SALTANDO!"
            color_estado = (0, 255, 0)

        # ── Detectar SENTADILLA (agacharse) ──
        elif nariz_y > UMBRAL_AGACHARSE:
            if estado_anterior != "agachado":
                pyautogui.keyDown('down')
                estado_anterior = "agachado"
            texto_estado = "AGACHADO!"
            color_estado = (0, 0, 255)

        # ── Posición normal (corriendo) ──
        else:
            if estado_anterior == "agachado":
                pyautogui.keyUp('down')
            estado_anterior = "normal"
            texto_estado = "CORRIENDO"
            color_estado = (255, 200, 0)
    else:
        if estado_anterior == "agachado":
            pyautogui.keyUp('down')
        estado_anterior = "normal"

    # Barra de estado visual
    cv2.rectangle(image, (0, 0), (320, 40), (0, 0, 0), -1)
    cv2.putText(image, texto_estado, (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, color_estado, 2)

    cv2.imshow('Dino Cam Control', image)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()