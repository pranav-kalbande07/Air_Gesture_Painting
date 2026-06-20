"""
Air Gesture Painting
====================
Draw on a digital canvas using only hand gestures — no mouse, no stylus.

Controls
--------
  Index finger only (↑)         → Draw mode
  Index + Middle fingers (↑↑)   → Hover / select from toolbar
  All 5 fingers open            → Clear canvas
  Hover finger over toolbar     → Select color / brush size / CLEAR button
  S key                         → Save painting as PNG
  Q / ESC key                   → Quit

Requirements
------------
  pip install opencv-python mediapipe numpy
"""

import cv2
import numpy as np
import sys
import os

from hand_detector import HandDetector
from canvas import Canvas
from ui import Toolbar, TOOLBAR_HEIGHT


# ── App config ────────────────────────────────────────────────────────
CAMERA_ID       = 0        # webcam index (try 1 if 0 doesn't work)
FRAME_W         = 1280
FRAME_H         = 720
SHOW_LANDMARKS  = True     # toggle hand skeleton display
SAVE_DIR        = "."      # directory for saved paintings


def main():
    # ── Open webcam ───────────────────────────────────────────────────
    cap = cv2.VideoCapture(CAMERA_ID)
    if not cap.isOpened():
        print("ERROR: Could not open webcam. Check CAMERA_ID in main.py.")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    cap.set(cv2.CAP_PROP_FPS, 30)

    # Read one frame to get actual dimensions (camera may not support 1280×720)
    ret, frame = cap.read()
    if not ret:
        print("ERROR: Failed to read from webcam.")
        sys.exit(1)

    h, w = frame.shape[:2]

    # ── Initialise modules ────────────────────────────────────────────
    detector = HandDetector(max_hands=1, detection_confidence=0.8)
    canvas   = Canvas(w, h)
    toolbar  = Toolbar(w, h)

    # Active state
    active_color = toolbar.swatches[0][4]   # first swatch BGR
    active_brush = toolbar.active_brush
    last_hit     = None          # last toolbar hit while hovering
    status_msg   = "Show index finger to draw"
    status_timer = 0

    def set_status(msg, duration=60):
        nonlocal status_msg, status_timer
        status_msg  = msg
        status_timer = duration

    print("Air Gesture Painting started. Press Q or ESC to quit, S to save.")
    print(f"Window size: {w}×{h}")

    # ── Main loop ─────────────────────────────────────────────────────
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Mirror so it feels like a mirror
        frame = cv2.flip(frame, 1)

        # ── Hand detection ────────────────────────────────────────────
        frame = detector.find_hands(frame, draw=SHOW_LANDMARKS)
        tip   = detector.index_tip()

        # ── Gesture logic ─────────────────────────────────────────────
        if detector.hand_detected():

            # ---- ALL FINGERS UP → clear canvas ----------------------
            if detector.is_clear_gesture():
                canvas.clear()
                canvas.reset_hover()
                last_hit = None
                set_status("Canvas cleared!")

            # ---- HOVER MODE (index + middle) → toolbar selection ----
            elif detector.is_hover_mode() and tip is not None:
                canvas.lift_pen()
                hit = toolbar.hit_test(tip)

                if hit == last_hit and hit is not None:
                    if canvas.register_hover():
                        kind, val = hit
                        if kind == 'color':
                            active_color = val
                            set_status("Color selected")
                        elif kind == 'brush':
                            active_brush = val
                            set_status(f"Brush size: {val}")
                        elif kind == 'clear':
                            canvas.clear()
                            set_status("Canvas cleared!")
                        canvas.reset_hover()
                        last_hit = None
                else:
                    last_hit = hit
                    canvas.reset_hover()

                # Visual feedback: circle at fingertip
                if tip:
                    cv2.circle(frame, tip, 12, (255, 255, 255), 2)
                    cv2.circle(frame, tip, 4,  (255, 255, 255), -1)

            # ---- DRAW MODE (index only) → paint on canvas -----------
            elif detector.is_drawing_mode() and tip is not None:
                canvas.reset_hover()
                last_hit = None

                # Don't draw inside the toolbar area
                if tip[1] > TOOLBAR_HEIGHT + 10:
                    canvas.draw_line(tip, active_color, active_brush)
                    # Cursor dot
                    cv2.circle(frame, tip, active_brush,
                               active_color, -1)
                    cv2.circle(frame, tip, active_brush + 2,
                               (255, 255, 255), 1)
                else:
                    canvas.lift_pen()

            else:
                canvas.lift_pen()
                canvas.reset_hover()
                last_hit = None

        else:
            canvas.lift_pen()
            canvas.reset_hover()
            last_hit = None

        # ── Composite canvas onto frame ───────────────────────────────
        frame = canvas.blend_onto(frame)

        # ── Draw toolbar ──────────────────────────────────────────────
        toolbar.draw(frame, active_color, active_brush)

        # ── Hover progress bar (show fill % of the 20-frame hold) ────
        if last_hit is not None and detector.is_hover_mode():
            pct = canvas._hover_frames / 20.0
            bar_w = int(200 * pct)
            cv2.rectangle(frame, (10, h - 30), (210, h - 14), (60, 60, 60), -1)
            cv2.rectangle(frame, (10, h - 30), (10 + bar_w, h - 14), (0, 200, 120), -1)
            cv2.putText(frame, "Hold to select", (15, h - 17),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        # ── Status message ────────────────────────────────────────────
        if status_timer > 0:
            cv2.putText(frame, status_msg, (w // 2 - 150, h - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 200), 2)
            status_timer -= 1

        # ── Mode indicator (bottom-left) ──────────────────────────────
        if detector.hand_detected():
            if detector.is_drawing_mode():
                mode_text, mode_color = "DRAWING", (0, 255, 120)
            elif detector.is_hover_mode():
                mode_text, mode_color = "SELECTING", (255, 200, 0)
            elif detector.is_clear_gesture():
                mode_text, mode_color = "CLEAR!", (0, 100, 255)
            else:
                mode_text, mode_color = "HAND DETECTED", (180, 180, 180)
        else:
            mode_text, mode_color = "NO HAND", (80, 80, 80)

        cv2.putText(frame, mode_text, (14, h - 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, mode_color, 2)

        # ── Key bindings hint ─────────────────────────────────────────
        cv2.putText(frame, "S=Save  Q=Quit", (w - 160, h - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (120, 120, 120), 1)

        # ── Display ───────────────────────────────────────────────────
        cv2.imshow("Air Gesture Painting", frame)

        # ── Keyboard input ────────────────────────────────────────────
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), 27):      # Q or ESC → quit
            break
        elif key == ord('s'):          # S → save
            fname = canvas.save(SAVE_DIR)
            set_status(f"Saved: {os.path.basename(fname)}", 90)
            print(f"Painting saved → {fname}")

    # ── Cleanup ───────────────────────────────────────────────────────
    cap.release()
    cv2.destroyAllWindows()
    print("Bye!")


if __name__ == "__main__":
    main()
