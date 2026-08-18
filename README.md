# Hand Controller & Virtual Mouse

A computer vision project that turns your webcam into an interactive controller using real-time hand tracking powered by **MediaPipe** and **OpenCV**. Control your mouse cursor, click & drag, play Dino runner games, and switch modes seamlessly with hand gestures!

---

## 📌 Features

- 🖱️ **Virtual Mouse (Hover)**: Move your cursor smoothly across your screen by raising your **Index finger + Thumb** (with other 3 fingers folded).
- 🤏 **Click & Drag**: Fold your **Thumb** inward while keeping your Index finger up to hold/drag items.
- ✋ **Release / Drop**: Re-open your **Thumb** to release the click and return to smooth hovering.
- 🦖 **Dino Game / Space Mode**: Make a **Fist** to trigger Spacebar (jump in Chrome Dino runner game).
- 🤟 **Mode Switching**: Make the **Spider-Man sign** (🤟) or press `M` on your keyboard to toggle between Mouse Mode and Space Mode.
- ⌨️ **Easy Exit**: Press `Q` or `ESC` anytime to close the application.

---

## 🚀 Getting Started (Step-by-Step Guide)

Follow these simple steps to clone, set up, and run the project locally on your machine:

### 1️⃣ Clone the Repository
Clone the project repository to your local computer:
```bash
git clone https://github.com/m-elramsesy/Hand-Controller.git
```

### 2️⃣ Navigate into the Project Folder
Move into the cloned project directory:
```bash
cd Hand-Controller
```

*(Optional) Create and activate a virtual environment:*
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install Requirements
Install all necessary Python dependencies:
```bash
pip install -r requirements.txt
```

### 4️⃣ Run the Application
Start the main program and your webcam feed:
```bash
python main.py
```

---

## ✋ Hand Gestures Guide

### 🖱️ 1. Mouse Mode
| Gesture | Action | Description |
| :--- | :--- | :--- |
| **Index + Thumb Up** | **Move Cursor (Hover)** | Move mouse cursor around the screen |
| **Fold Thumb Inward** | **Click & Drag (Hold)** | Press and hold left mouse button for dragging |
| **Open Thumb** | **Release (Drop)** | Release left mouse button |

### 🦖 2. Space Mode (Chrome Dino Game)
| Gesture | Action | Description |
| :--- | :--- | :--- |
| **Fist (All fingers folded)** | **Jump / Spacebar** | Triggers Space key press |
| **Open Hand** | **Ready** | Releases Space key |

### 🔄 3. General Shortcuts & Gestures
| Gesture / Key | Action |
| :--- | :--- |
| **🤟 Spider-Man Sign** or **`M` Key** | Switch between Mouse Mode & Space Mode |
| **`Q` Key** or **`ESC` Key** | Exit the program |

---

## 📁 Project Structure

```text
Hand-Controller/
├── main.py               # Main application entry point & webcam loop
├── mouse_controller.py   # Cursor movement, smoothing & click/drag logic
├── space_controller.py   # Spacebar triggering logic for Dino runner
├── requirements.txt      # Required dependencies (opencv-python, mediapipe, pynput)
└── README.md             # Project documentation & instructions
```

---

## 🛠️ Built With

- **Python 3**
- **[OpenCV](https://opencv.org/)** - Real-time computer vision & webcam feed processing
- **[MediaPipe](https://google.github.io/mediapipe/)** - High-fidelity hand landmark detection
- **[pynput](https://pynput.readthedocs.io/)** - Cross-platform mouse & keyboard control
