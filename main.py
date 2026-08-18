"""AI Hand Controller & Virtual Mouse - Main Orchestrator.

Uses MediaPipe Hands and pure geometric algorithms for:
 - Virtual Mouse Hover (Index + Thumb extended)
 - Mouse Click & Drag (Fold Thumb inward)
 - Mode Switch: Spider-Man gesture (🤟) or 'M' key
 - Space Mode: Closed Fist for Dino runner jump
"""

import os
import sys
import time
import math
from typing import List, Tuple

# Suppress low-level C logging noise from dependencies
try:
    devnull_fd = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull_fd, 2)
    os.close(devnull_fd)
except Exception:
    pass

# Ensure UTF-8 output encoding across Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import cv2
import mediapipe as mp

from space_controller import SpaceController, euclidean_dist
from mouse_controller import VirtualMouseController

# Resilient MediaPipe Solutions Import
try:
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
except AttributeError:
    import mediapipe.python.solutions.hands as mp_hands
    import mediapipe.python.solutions.drawing_utils as mp_drawing


def get_screen_resolution() -> Tuple[int, int]:
    """Retrieve screen dimensions across Windows and multi-platform fallbacks."""
    try:
        import ctypes
        user32 = ctypes.windll.user32
        user32.SetProcessDPIAware()
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    except Exception:
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            return root.winfo_screenwidth(), root.winfo_screenheight()
        except Exception:
            return 1920, 1080


def is_spiderman_gesture(landmarks: List) -> bool:
    """Detect Spider-Man / Rock-on gesture (Index, Pinky, Thumb extended; Middle, Ring folded)."""
    wrist = landmarks[0]
    index_tip, index_mcp = landmarks[8], landmarks[5]
    middle_tip, middle_mcp = landmarks[12], landmarks[9]
    ring_tip, ring_mcp = landmarks[16], landmarks[13]
    pinky_tip, pinky_mcp = landmarks[20], landmarks[17]
    thumb_tip, thumb_mcp = landmarks[4], landmarks[2]

    palm_size = max(euclidean_dist(index_mcp, wrist), 0.01)

    index_ext = euclidean_dist(index_tip, wrist) > euclidean_dist(index_mcp, wrist) * 1.2
    pinky_ext = euclidean_dist(pinky_tip, wrist) > euclidean_dist(pinky_mcp, wrist) * 1.2
    thumb_ext = euclidean_dist(thumb_tip, middle_mcp) > palm_size * 0.65
    middle_fold = euclidean_dist(middle_tip, wrist) < euclidean_dist(middle_mcp, wrist) * 1.25
    ring_fold = euclidean_dist(ring_tip, wrist) < euclidean_dist(ring_mcp, wrist) * 1.25

    return index_ext and pinky_ext and thumb_ext and middle_fold and ring_fold


def main() -> None:
    """Main execution loop."""
    screen_w, screen_h = get_screen_resolution()

    # Initialize standard MediaPipe Hands (Lightweight & Pure Algorithm)
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    )

    # Initialize sub-controllers
    space_ctrl = SpaceController()
    mouse_ctrl = VirtualMouseController(screen_w=screen_w, screen_h=screen_h)

    # Initialize webcam capture
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    window_name = "AI Hand Controller & Virtual Mouse"
    cv2.namedWindow(window_name, cv2.WINDOW_AUTOSIZE)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)

    current_mode = "MOUSE"
    prev_spiderman = False
    prev_time = time.time()

    # Active tracking box margins on camera frame (15% inner padding)
    margin_x, margin_y = 0.15, 0.15

    print("=" * 65)
    print(" [AI] Hand Controller & Virtual Mouse")
    print("=" * 65)
    print(" Mouse Controls:")
    print("  - [Hover / Move]  : Raise Index + Thumb (Fold Middle, Ring, Pinky)")
    print("  - [Click / Drag]  : Fold Thumb while keeping Index raised")
    print("  - [Release / Drop]: Re-open Thumb to release click")
    print("\n Space Controls:")
    print("  - Close hand into a FIST to trigger Spacebar (Dino Jump)")
    print("\n Mode Switching:")
    print("  - [🤟] Spider-Man Sign or Press 'M' key (Switches ONCE per gesture)")
    print("\n Exit:")
    print("  - Press 'Q' or 'ESC' to exit")
    print("=" * 65)

    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                continue

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False
            results = hands.process(rgb)

            curr_time = time.time()
            fps = 1.0 / max(curr_time - prev_time, 0.001)
            prev_time = curr_time

            status_text = f"MODE: {current_mode}"
            status_color = (0, 200, 255) if current_mode == "MOUSE" else (0, 180, 0)

            # Draw Region of Interest (ROI) box
            roi_x1, roi_y1 = int(w * margin_x), int(h * margin_y)
            roi_x2, roi_y2 = int(w * (1 - margin_x)), int(h * (1 - margin_y))
            cv2.rectangle(frame, (roi_x1, roi_y1), (roi_x2, roi_y2), (100, 100, 100), 1, cv2.LINE_AA)

            if results.multi_hand_landmarks:
                hand_landmarks = results.multi_hand_landmarks[0]
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                landmarks = hand_landmarks.landmark
                is_spiderman = is_spiderman_gesture(landmarks)

                # Check Spider-Man (🤟) gesture algorithm for mode switching (triggers ONCE per gesture)
                if is_spiderman:
                    if not prev_spiderman:
                        current_mode = "SPACE" if current_mode == "MOUSE" else "MOUSE"
                        print(f"-> Mode switched to: {current_mode}")
                    status_text = f"MODE: {current_mode} (SPIDER-MAN HELD)"
                    status_color = (255, 0, 255)

                else:
                    # Dispatch to corresponding controller
                    if current_mode == "SPACE":
                        status_text, status_color = space_ctrl.process(landmarks)
                    elif current_mode == "MOUSE":
                        status_text, status_color = mouse_ctrl.process(landmarks, frame, curr_time)

                prev_spiderman = is_spiderman

            else:
                prev_spiderman = False
                status_text = f"NO HAND ({current_mode})"
                status_color = (80, 80, 80)

            # Render HUD Header
            cv2.rectangle(frame, (0, 0), (w, 55), (20, 20, 20), -1)
            cv2.rectangle(frame, (0, 0), (w, 55), status_color, 2)
            cv2.putText(frame, status_text, (15, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.75, status_color, 2, cv2.LINE_AA)
            cv2.putText(frame, f"FPS: {fps:.0f}", (w - 110, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2, cv2.LINE_AA)

            # Render HUD Footer
            cv2.rectangle(frame, (0, h - 30), (w, h), (10, 10, 10), -1)
            cv2.putText(
                frame,
                "[Index+Thumb] Hover | [Fold Thumb] Drag | [🤟 / M] Mode | [Q/ESC] Exit",
                (10, h - 9),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.42,
                (180, 180, 180),
                1,
                cv2.LINE_AA
            )

            cv2.imshow(window_name, frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("m"), ord("M")):
                current_mode = "SPACE" if current_mode == "MOUSE" else "MOUSE"
                print(f"-> Mode switched to: {current_mode}")
            elif key in (27, ord("q"), ord("Q")):
                break

    except Exception as exc:
        print(f"\n[ERROR] Runtime exception: {exc}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        hands.close()
        print("Application closed cleanly.")


if __name__ == "__main__":
    main()
