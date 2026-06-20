<div align="center">

# 🎨 Air Gesture Painting

### Draw digitally using only your hand — no mouse, no stylus, no touch screen!

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-00897B?style=for-the-badge&logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

</div>

---

## ✨ What is this?

**Air Gesture Painting** is a real-time interactive painting application that lets you draw on a digital canvas using only your **hand gestures** captured through your webcam. Powered by **MediaPipe** for hand tracking and **OpenCV** for rendering — zero physical tools needed!

---

## 🚀 Features

| 🔧 Feature | 📋 Detail |
|---|---|
| 🖐️ Real-time hand tracking | MediaPipe Hands — 21 landmarks at 30+ FPS |
| ☝️ Draw with your finger | Index finger tip acts as the brush |
| 🎮 Gesture-based controls | Different finger combos trigger different modes |
| 🎨 9 colors + eraser | Hoverable color palette at the top of screen |
| 🖌️ 4 brush sizes | Small to XL, selectable by hovering |
| ✨ Smooth lines | LINE_AA anti-aliasing + round caps |
| 💾 Save painting | Press `S` to export as a timestamped PNG |
| 🗑️ Clear canvas | Open all 5 fingers, or hover over CLEAR button |

---

## 🤌 Gesture Controls

```
☝️  Index finger only        →  DRAW MODE    Paint on the canvas
✌️  Index + Middle fingers   →  SELECT MODE  Hover over toolbar
🖐️  All 5 fingers open       →  CLEAR        Wipes canvas instantly
```

### 🎯 How to select color / brush (SELECT MODE)

```
1. Raise index + middle fingers together  ✌️
2. Point your finger at any color swatch or brush size
3. Hold steady for ~0.7 seconds
4. Watch the green progress bar fill up at the bottom
5. Done! Color / brush is selected ✅
```

---

## 📁 Project Structure

```
Air_Gesture_Painting/
│
├── 🐍 main.py              ← Entry point — run this!
├── 🖐️ hand_detector.py     ← MediaPipe wrapper + gesture logic
├── 🎨 canvas.py            ← Drawing canvas + compositing
├── 🖼️  ui.py               ← Toolbar layout + hit testing
├── 📋 requirements.txt     ← Python dependencies
├── ⚙️  RUN.bat             ← One-click launcher (Windows)
└── 📖 README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8 or higher → [Download here](https://python.org/downloads)
- A working webcam

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/pranav-kalbande07/Air_Gesture_Painting.git
cd Air_Gesture_Painting
```

**2. Create a virtual environment**
```bash
python -m venv venv
```

**3. Activate the virtual environment**
```bash
# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

**4. Install dependencies**
```bash
pip install -r requirements.txt
```

**5. Run the app!**
```bash
python main.py
```

### ⚡ Windows One-Click Launch
Just double-click **`RUN.bat`** — it handles everything automatically!

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|:---:|---|
| `S` | 💾 Save painting as PNG |
| `Q` | 🚪 Quit the application |
| `ESC` | 🚪 Quit the application |

---

## 💡 Tips for Best Results

> 💡 **Lighting** — Face a window or use a desk lamp. Good light is critical for MediaPipe to detect your hand accurately.

> 🖼️ **Background** — A plain, uncluttered background improves detection accuracy significantly.

> 📏 **Distance** — Keep your hand **40–70 cm** from the camera for best tracking.

> 🐢 **Speed** — Move slowly for smoother lines. Fast gestures can cause jagged strokes.

> 🧹 **Eraser** — Select the **"E"** swatch (far right of the palette) then draw normally to erase.

> 📷 **Camera not found?** — Open `main.py` and change `CAMERA_ID = 0` to `1` or `2`.

---

## 🏗️ How It Works

```
📷 Webcam Frame
        │
        ▼
🖐️ HandDetector.find_hands()
        │   MediaPipe → 21 (x,y) hand landmarks
        │
        ├─ fingers_up()  →  [thumb, index, middle, ring, pinky]
        │
        ├─ is_drawing_mode()    index only up  ☝️
        ├─ is_hover_mode()      index + middle ✌️
        └─ is_clear_gesture()   all 5 open     🖐️
                │
                ▼
        🔀 Mode Routing (main.py)
                │
        ┌───────┼───────┐
        ▼       ▼       ▼
      DRAW    HOVER   CLEAR
        │       │       │
   draw_line  hit_test  clear()
        │       │
        └───────┘
                │
                ▼
        🎨 Canvas.blend_onto(frame)
                │
                ▼
        🖼️ Toolbar.draw(frame)
                │
                ▼
        🖥️ cv2.imshow()
```

---

## 🔮 Future Improvements

- [ ] ↩️ **Undo** — fist gesture pops the last canvas snapshot
- [ ] 🔷 **Shape tools** — pinch gesture to draw circles / rectangles
- [ ] 📏 **Dynamic thickness** — thinner lines when moving fast
- [ ] 🖼️ **Background image** — load a photo as canvas base
- [ ] 🎞️ **Export to GIF** — record and stitch frames with imageio
- [ ] 🌈 **Custom color picker** — pick any color, not just presets

---

## 🛠️ Tech Stack

- **[Python 3.8+](https://python.org)** — Core language
- **[OpenCV](https://opencv.org)** — Video capture, drawing, rendering
- **[MediaPipe](https://mediapipe.dev)** — Real-time hand landmark detection
- **[NumPy](https://numpy.org)** — Canvas array manipulation

---

<div align="center">

Made with ❤️ by [pranav-kalbande07](https://github.com/pranav-kalbande07)

⭐ Star this repo if you found it useful!

</div>
