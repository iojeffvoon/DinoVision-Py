"""
Dino Cam Control — Punto de entrada principal.
Controla el Chrome Dino con movimientos de tu cuerpo usando la cámara web.

Uso:
    python main.py              → Inicia en modo fácil
    python main.py --nivel dificil  → Inicia en modo difícil
    python main.py --help       → Muestra ayuda
"""

import sys
import argparse
import cv2
import time

from config import (
    CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS,
    POSE_MODEL_COMPLEXITY, POSE_MIN_DETECTION_CONF,
    POSE_MIN_TRACKING_CONF, POSE_SMOOTH_LANDMARKS,
    CALIBRATION_SECONDS, LEVELS, DEFAULT_LEVEL,
    SENSITIVITY_PRESETS, DEFAULT_SENSITIVITY_EASY, DEFAULT_SENSITIVITY_HARD,
)
from detector import PoseDetector
from controller import GameController


def parse_args():
    """Parsea argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="🦕 Dino Cam Control — Juega Chrome Dino con tu cuerpo!",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Niveles disponibles:\n"
            "  facil    - Agáchate y sube para saltar; agáchate para bajar\n"
            "  dificil  - Salta/ponte de puntitas para saltar; agáchate para bajar\n"
            "\nEjemplos:\n"
            "  python main.py\n"
            "  python main.py --nivel dificil\n"
        ),
    )
    parser.add_argument(
        "--nivel", "-n",
        choices=list(LEVELS.keys()),
        default=DEFAULT_LEVEL,
        help=f"Nivel de dificultad (default: {DEFAULT_LEVEL})",
    )
    return parser.parse_args()


def setup_camera():
    """Inicializa la cámara con captura en hilo separado (latencia mínima)."""
    from camera import CameraCapture
    cap = CameraCapture(CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS)
    if not cap.isOpened():
        print("❌ Error: No se pudo abrir la cámara.")
        print("   Verifica que tu cámara esté conectada y no esté en uso.")
        sys.exit(1)
    cap.start()
    return cap


def draw_calibration(image, remaining):
    """Callback para dibujar el overlay de calibración."""
    cv2.rectangle(image, (0, 0), (CAMERA_WIDTH, 70), (0, 0, 0), -1)
    cv2.putText(image, f"Calibrando... {remaining}s", (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.putText(image, "Parate normalmente y no te muevas", (10, 55),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)


def draw_hud(image, status_text, status_color, level_name, fps):
    """Dibuja la barra de estado (HUD) sobre la imagen."""
    # Fondo negro semitransparente
    cv2.rectangle(image, (0, 0), (CAMERA_WIDTH, 50), (0, 0, 0), -1)

    # Estado del jugador
    cv2.putText(image, status_text, (10, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, status_color, 2)

    # Nivel y FPS
    info_text = f"{level_name.upper()} | {fps:.0f} FPS"
    cv2.putText(image, info_text, (10, 42),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (180, 180, 180), 1)

    # Tecla para salir
    cv2.putText(image, "ESC=Salir", (CAMERA_WIDTH - 90, 42),
                cv2.FONT_HERSHEY_SIMPLEX, 0.35, (120, 120, 120), 1)


def draw_controls(image, sensitivity_index, presets):
    """Dibuja la barra inferior con controles de sensibilidad."""
    h, w = image.shape[:2]
    bar_h = 32
    bar_y = h - bar_h

    # Fondo negro
    cv2.rectangle(image, (0, bar_y), (w, h), (0, 0, 0), -1)

    # Nombre del preset actual
    preset = presets[sensitivity_index]
    is_custom = (sensitivity_index == len(presets) - 1)
    label = f"Sens: {preset['name']}"
    cv2.putText(image, label, (8, bar_y + 14),
                cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 255), 1)

    # Dibujar botones 1-6 como indicadores
    btn_start_x = 8
    btn_y = bar_y + 26
    for i in range(len(presets)):
        num = str(i + 1)
        is_active = (i == sensitivity_index)
        color = (0, 255, 255) if is_active else (100, 100, 100)
        bx = btn_start_x + i * 30
        if is_active:
            cv2.rectangle(image, (bx - 1, btn_y - 10), (bx + 20, btn_y + 2),
                          color, -1)
            cv2.putText(image, num, (bx + 4, btn_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 0, 0), 2)
        else:
            cv2.putText(image, num, (bx + 4, btn_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.33, color, 1)

    # Ayuda: si estamos en Custom, mostrar W/S/I/K
    if is_custom:
        cv2.putText(image, "WS:Salto IK:Agache", (w - 145, bar_y + 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.28, (0, 200, 200), 1)
    cv2.putText(image, "1-6:Modo R:Recal", (w - 128, bar_y + 26),
                cv2.FONT_HERSHEY_SIMPLEX, 0.28, (120, 120, 120), 1)


def draw_guides(image, jump_threshold, crouch_threshold, current_y):
    """Dibuja líneas guía horizontales mostrando los umbrales de salto/agacharse."""
    h, w = image.shape[:2]

    # Convertir umbrales normalizados a píxeles
    jump_px = int(jump_threshold * h)
    crouch_px = int(crouch_threshold * h)

    # ── Línea de SALTO (verde, punteada) ──────────────────────────
    for x in range(0, w, 18):
        cv2.line(image, (x, jump_px), (min(x + 10, w), jump_px),
                 (0, 255, 0), 1)
    cv2.putText(image, "^ SALTAR", (w - 85, jump_px - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)

    # ── Línea de AGACHARSE (roja, punteada) ───────────────────────
    for x in range(0, w, 18):
        cv2.line(image, (x, crouch_px), (min(x + 10, w), crouch_px),
                 (0, 0, 255), 1)
    cv2.putText(image, "v AGACHARSE", (w - 110, crouch_px + 14),
                cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)

    # ── Marcador de posición actual ───────────────────────────────
    if current_y is not None:
        cur_px = int(current_y * h)
        # Color según la zona en la que estés
        if cur_px < jump_px:
            color = (0, 255, 0)      # Verde — zona de salto
        elif cur_px > crouch_px:
            color = (0, 0, 255)      # Rojo — zona de agacharse
        else:
            color = (0, 255, 255)    # Amarillo — zona normal

        # Triángulo indicador en el borde izquierdo
        cv2.line(image, (0, cur_px), (20, cur_px), color, 3)
        cv2.circle(image, (25, cur_px), 5, color, -1)


def main():
    """Bucle principal del programa."""
    args = parse_args()
    level_name = args.nivel
    level_config = LEVELS[level_name]

    # ── Banner ────────────────────────────────────────────────────────
    print("\n" + "=" * 55)
    print("  🦕  DINO CAM CONTROL")
    print("=" * 55)
    print(f"  Nivel: {level_name.upper()}")
    print(f"  {level_config['description']}")
    print("=" * 55)

    # ── Inicializar componentes ───────────────────────────────────────
    cap = setup_camera()
    detector = PoseDetector(
        model_complexity=POSE_MODEL_COMPLEXITY,
        min_detection=POSE_MIN_DETECTION_CONF,
        min_tracking=POSE_MIN_TRACKING_CONF,
        smooth=POSE_SMOOTH_LANDMARKS,
    )

    # ── Calibración ───────────────────────────────────────────────────
    print("\n📐 Calibrando... Párate normalmente frente a la cámara.")
    print(f"   Tienes {CALIBRATION_SECONDS} segundos.\n")

    use_shoulders = level_config["use_shoulders"]
    normal_pos = detector.calibrate(
        cap, CALIBRATION_SECONDS, use_shoulders, draw_calibration
    )

    # ── Crear controlador ─────────────────────────────────────────────
    controller = GameController(level_config, normal_pos)

    # ── Sensibilidad inicial según nivel ──────────────────────────────
    if level_name == "facil":
        sens_index = DEFAULT_SENSITIVITY_EASY
    else:
        sens_index = DEFAULT_SENSITIVITY_HARD
    controller.set_sensitivity(SENSITIVITY_PRESETS[sens_index]["offset"])

    print(f"\n✅ ¡Calibración completa!")
    print(f"   Posición normal:    {normal_pos:.4f}")
    print(f"   Umbral salto:       {controller.jump_threshold:.4f}")
    print(f"   Umbral agacharse:   {controller.crouch_threshold:.4f}")
    print(f"   Sensibilidad:       {SENSITIVITY_PRESETS[sens_index]['name']}")
    print(f"\n🎮 ¡Abre Chrome Dino y a jugar!")
    print(f"   1-5 = sensibilidad fija | 6 = modo Custom (W/S I/K)")
    print(f"   R = recalibrar | ESC = salir\n")

    # ── Bucle de juego ────────────────────────────────────────────────
    prev_time = time.time()
    fps = 0.0

    try:
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                continue

            image = cv2.flip(image, 1)
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # Procesar pose
            results = detector.process(rgb)
            detector.draw_landmarks(image, results)

            # Obtener posición y actualizar controlador
            pos_y = detector.get_position_y(results, use_shoulders)
            status_text, status_color = controller.update(pos_y)

            # Calcular FPS
            now = time.time()
            dt = now - prev_time
            if dt > 0:
                fps = 0.8 * fps + 0.2 * (1.0 / dt)
            prev_time = now

            # Dibujar guías visuales, controles y HUD
            draw_guides(image, controller.jump_threshold,
                        controller.crouch_threshold, pos_y)
            draw_controls(image, sens_index, SENSITIVITY_PRESETS)
            draw_hud(image, status_text, status_color, level_name, fps)

            cv2.imshow('Dino Cam Control', image)

            # ── Manejo de teclas ──────────────────────────────────────
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
            elif ord('1') <= key <= ord('6'):
                sens_index = key - ord('1')  # 0-5
                new_offset = SENSITIVITY_PRESETS[sens_index]["offset"]
                controller.set_sensitivity(new_offset)
                name = SENSITIVITY_PRESETS[sens_index]['name']
                if sens_index == 5:
                    print(f"🎚  {name}: Usa W/S (salto) I/K (agache) para ajustar")
                else:
                    print(f"🎚  Sensibilidad: {name} (offset: {new_offset})")
            # ── Ajuste manual SOLO en modo Custom (6) ────────────────
            elif sens_index == 5:  # Solo funciona en Custom
                if key in (ord('w'), ord('W')):
                    controller.adjust_jump(-0.01)
                    print(f"📏 Salto:  {controller.jump_threshold:.3f} (↑)")
                elif key in (ord('s'), ord('S')):
                    controller.adjust_jump(0.01)
                    print(f"📏 Salto:  {controller.jump_threshold:.3f} (↓)")
                elif key in (ord('i'), ord('I')):
                    controller.adjust_crouch(-0.01)
                    print(f"📏 Agache: {controller.crouch_threshold:.3f} (↑)")
                elif key in (ord('k'), ord('K')):
                    controller.adjust_crouch(0.01)
                    print(f"📏 Agache: {controller.crouch_threshold:.3f} (↓)")
            # ── Recalibrar ───────────────────────────────────────
            elif key in (ord('r'), ord('R')):
                print("\n📐 Recalibrando... Párate normalmente.")
                normal_pos = detector.calibrate(
                    cap, CALIBRATION_SECONDS, use_shoulders, draw_calibration
                )
                controller = GameController(level_config, normal_pos)
                controller.set_sensitivity(
                    SENSITIVITY_PRESETS[sens_index]["offset"])
                print(f"✅ Recalibrado! Posición: {normal_pos:.4f}")

    except KeyboardInterrupt:
        print("\n⏹  Interrumpido por el usuario.")
    finally:
        controller.release()
        detector.close()
        cap.release()
        cv2.destroyAllWindows()
        print("👋 ¡Hasta la próxima!")


if __name__ == "__main__":
    main()
