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
    """Inicializa y configura la cámara."""
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("❌ Error: No se pudo abrir la cámara.")
        print("   Verifica que tu cámara esté conectada y no esté en uso.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, CAMERA_FPS)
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

    print(f"\n✅ ¡Calibración completa!")
    print(f"   Posición normal:    {normal_pos:.4f}")
    print(f"   Umbral salto:       {controller.jump_threshold:.4f}")
    print(f"   Umbral agacharse:   {controller.crouch_threshold:.4f}")
    print(f"\n🎮 ¡Abre Chrome Dino y a jugar! (ESC para salir)\n")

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
                fps = 0.8 * fps + 0.2 * (1.0 / dt)  # EMA suavizado
            prev_time = now

            # Dibujar HUD
            draw_hud(image, status_text, status_color, level_name, fps)

            cv2.imshow('Dino Cam Control', image)

            if cv2.waitKey(1) & 0xFF == 27:
                break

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
