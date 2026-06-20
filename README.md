# Air Gesture Painting 🎨✋

Draw on a digital canvas using **only your hand gestures** — no mouse, no stylus, no touch screen.
Built with Python, OpenCV, and MediaPipe.

---

## Features

| Feature | Detail |
|---|---|
| Real-time hand tracking | MediaPipe Hands — 21 landmarks at 30+ FPS |
| Draw with your finger | Index finger tip acts as the brush |
| Gesture-based controls | Different finger combos trigger different modes |
| 9 colors + eraser | Hoverable color palette at the top |
| 4 brush sizes | Small to XL, selectable by hover |
| Smooth lines | LINE_AA anti-aliasing + round caps |
| Save painting | Press S to export as a timestamped PNG |
| Canvas clear | Open all 5 fingers, or hover over CLEAR |

---

## Gestures

```
☝️  Index finger up only          → DRAW MODE   (paint on canvas)
✌️  Index + Middle fingers up     → SELECT MODE  (hover over toolbar to pick color/brush)
🖐️  All 5 fingers open            → CLEAR CANVAS instantly
```

### Selecting from the toolbar (SELECT MODE)
1. Raise index + middle fingers together
2. Point at any color swatch, brush circle, or the CLEAR button
3. Hold steady for ~0.7 seconds — a green progress bar fills at the bottom
4. Release → selection applied!

---

## Project structure

```
air_gesture_painting/
├── main.py            ← Entry point — run this
├── hand_detector.py   ← MediaPipe wrapper + gesture logic
├── canvas.py          ← Drawing canvas + compositing
├── ui.py              ← Toolbar layout + hit testing
├── requirements.txt
└── README.md
```

---

## Installation & run

```bash
# 1. Clone or download this folder
cd air_gesture_painting

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run!
python main.py
```

### Camera not found?
Open `main.py` and change:
```python
CAMERA_ID = 0   # try 1, 2, … if 0 doesn't work
```

---

## Keyboard shortcuts

| Key | Action |
|---|---|
| `S` | Save painting as PNG |
| `Q` or `ESC` | Quit |

---

## Tips for best results

- **Lighting**: face a window or use a desk lamp — good light is critical for MediaPipe.
- **Background**: a plain, uncluttered background improves detection accuracy.
- **Distance**: keep your hand ~40–70 cm from the camera.
- **Speed**: move slowly for smoother lines; fast gestures can cause jagged strokes.
- **Eraser**: select the "E" swatch (far right of palette) then draw normally.

---

## How it works (architecture)

```
Webcam frame
    │
    ▼
HandDetector.find_hands()
    │  MediaPipe processes RGB frame → 21 (x,y) landmarks
    │
    ├─ fingers_up() → [thumb, index, middle, ring, pinky] booleans
    │
    ├─ is_drawing_mode()   → index only up
    ├─ is_hover_mode()     → index + middle up
    └─ is_clear_gesture()  → all 5 up
         │
         ▼
    Mode routing in main.py
         │
         ├─ DRAW    → Canvas.draw_line(tip, color, brush)
         ├─ HOVER   → Toolbar.hit_test(tip) → color/brush/clear selection
         └─ CLEAR   → Canvas.clear()
              │
              ▼
         Canvas.blend_onto(frame)   ← composites paint layer onto webcam
              │
              ▼
         Toolbar.draw(frame)        ← overlays UI on top
              │
              ▼
         cv2.imshow()
```

---

## Extending the project

- **Undo** — keep a stack of canvas snapshots; fist gesture pops one.
- **Shape tools** — detect pinch gesture to draw circles/rectangles.
- **Thickness by speed** — thinner lines when moving fast, thicker when slow.
- **Background image** — load an image as the canvas base instead of black.
- **Export to GIF** — record frames and stitch with imageio.
