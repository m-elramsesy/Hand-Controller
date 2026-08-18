# 🤖 AI Hand Controller & Virtual Mouse

A simple Python project that uses your webcam and pure hand-tracking algorithms (MediaPipe & OpenCV) to control your computer with hand gestures!

---

## 📌 Features

- 🖱️ **Virtual Mouse (Hover)**: Move your mouse cursor smoothly across the screen by raising your **Index finger + Thumb** (keeping the other 3 fingers closed).
- 🤏 **Click & Drag**: Fold your **Thumb** inward while keeping your Index finger raised to click and drag items.
- ✋ **Release / Drop**: Re-open your **Thumb** to release the click (Drop) and resume hovering.
- 🦖 **Dino Game / Space Mode**: Close your hand into a **Fist** to press the Spacebar (jump in Chrome Dino runner).
- 🤟 **Mode Switching**: Make the **Spider-Man hand sign** (🤟) or press `M` on your keyboard to switch between Mouse and Space modes.

---

## 🚀 How to Run

1. **Install requirements**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the program**:
   ```bash
   python main.py
   ```

---

## ✋ Hand Gestures Guide

### 🖱️ 1. Mouse Mode
- **Move Cursor (Hover)**: Raise **Index finger + Thumb** (Middle, Ring, Pinky folded).
- **Click & Drag (Hold)**: Fold **Thumb** inward while keeping your Index finger up.
- **Release (Drop)**: Open your **Thumb** back up.

### 🦖 2. Space Mode (Chrome Dino Runner)
- **Jump**: Close your hand into a **Fist**.
- **Ready**: Open your hand.

### 🔄 3. General Controls
- **Switch Mode**: Spider-Man sign (🤟) or press `M`.
- **Exit**: Press `Q` or `ESC` on your keyboard.

---

## 📁 Project Files

- `main.py` - Main application orchestrator and webcam feed.
- `mouse_controller.py` - Virtual mouse cursor movement and Click & Drag logic.
- `space_controller.py` - Spacebar triggering logic for games.
- `requirements.txt` - Required Python packages (`opencv-python`, `mediapipe`, `pynput`).
