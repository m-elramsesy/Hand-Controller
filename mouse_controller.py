"""Virtual Mouse Controller Module.

Handles cursor motion mapping, Exponential Moving Average (EMA) smoothing,
and gesture-based Left Click, Hold, Drag & Drop interactions using geometric algorithms.
"""

import math
from typing import List, Tuple
import cv2
from pynput.mouse import Button, Controller as MouseController


def euclidean_dist(p1, p2) -> float:
    """Calculate Euclidean distance between two points."""
    return math.hypot(p1.x - p2.x, p1.y - p2.y)


class VirtualMouseController:
    """Controller handling virtual mouse cursor motion and click/drag gestures."""

    # Landmark indices
    WRIST = 0
    THUMB_MCP = 2
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_TIP = 20

    def __init__(
        self,
        screen_w: int,
        screen_h: int,
        margin_x: float = 0.15,
        margin_y: float = 0.15,
        smooth_factor: float = 0.25
    ):
        self.mouse = MouseController()
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.margin_x = margin_x
        self.margin_y = margin_y
        self.smooth_factor = smooth_factor

        self.curr_mouse_x = screen_w / 2.0
        self.curr_mouse_y = screen_h / 2.0
        self.is_mouse_down = False

    def process(
        self,
        landmarks: List,
        frame,
        curr_time: float
    ) -> Tuple[str, Tuple[int, int, int]]:
        """Process hand landmarks for cursor movement and click/drag interaction."""
        h, w, _ = frame.shape
        wrist = landmarks[self.WRIST]

        index_tip = landmarks[self.INDEX_TIP]
        index_mcp = landmarks[self.INDEX_MCP]
        middle_tip = landmarks[self.MIDDLE_TIP]
        middle_mcp = landmarks[self.MIDDLE_MCP]
        ring_tip = landmarks[self.RING_TIP]
        ring_mcp = landmarks[self.RING_MCP]
        pinky_tip = landmarks[self.PINKY_TIP]
        pinky_mcp = landmarks[self.PINKY_MCP]
        thumb_tip = landmarks[self.THUMB_TIP]
        thumb_mcp = landmarks[self.THUMB_MCP]

        palm_size = max(euclidean_dist(index_mcp, wrist), 0.01)

        # 1. Check if Middle, Ring, and Pinky are folded
        middle_fold = euclidean_dist(middle_tip, wrist) < euclidean_dist(middle_mcp, wrist) * 1.25
        ring_fold = euclidean_dist(ring_tip, wrist) < euclidean_dist(ring_mcp, wrist) * 1.25
        pinky_fold = euclidean_dist(pinky_tip, wrist) < euclidean_dist(pinky_mcp, wrist) * 1.25
        three_fingers_folded = middle_fold and ring_fold and pinky_fold

        # 2. Check if Index finger is extended
        index_ext = euclidean_dist(index_tip, wrist) > euclidean_dist(index_mcp, wrist) * 1.15

        # 3. Check Thumb state: Open (Hover) vs Folded (Click / Drag)
        thumb_dist_to_middle = euclidean_dist(thumb_tip, middle_mcp)
        thumb_dist_to_wrist = euclidean_dist(thumb_tip, wrist)
        thumb_mcp_dist_to_wrist = euclidean_dist(thumb_mcp, wrist)

        thumb_open = (thumb_dist_to_middle > palm_size * 0.65) and (thumb_dist_to_wrist > thumb_mcp_dist_to_wrist * 1.15)
        thumb_closed = not thumb_open

        # Interaction States:
        # Hover = Index extended + Thumb open + 3 fingers folded
        is_hovering = index_ext and thumb_open and three_fingers_folded
        # Click / Drag = Index extended + Thumb closed + 3 fingers folded
        is_clicking = index_ext and thumb_closed and three_fingers_folded

        # Map index tip coordinates to screen dimensions using ROI
        norm_x = (index_tip.x - self.margin_x) / max(1.0 - 2 * self.margin_x, 0.01)
        norm_y = (index_tip.y - self.margin_y) / max(1.0 - 2 * self.margin_y, 0.01)

        target_x = max(0, min(self.screen_w, norm_x * self.screen_w))
        target_y = max(0, min(self.screen_h, norm_y * self.screen_h))

        # Apply EMA smoothing
        self.curr_mouse_x += (target_x - self.curr_mouse_x) * self.smooth_factor
        self.curr_mouse_y += (target_y - self.curr_mouse_y) * self.smooth_factor

        # Move screen cursor if in active hover or click state
        if is_hovering or is_clicking:
            self.mouse.position = (int(self.curr_mouse_x), int(self.curr_mouse_y))

        tip_px = (int(index_tip.x * w), int(index_tip.y * h))

        # Handle Click & Hold / Drag and Release logic
        if is_clicking:
            if not self.is_mouse_down:
                self.mouse.press(Button.left)
                self.is_mouse_down = True

            status_text = "CLICK / DRAG (THUMB CLOSED)"
            status_color = (0, 255, 0)
            cv2.circle(frame, tip_px, 18, (0, 255, 0), -1)

        elif is_hovering:
            if self.is_mouse_down:
                self.mouse.release(Button.left)
                self.is_mouse_down = False

            status_text = "HOVERING (INDEX + THUMB)"
            status_color = (0, 200, 255)
            cv2.circle(frame, tip_px, 14, (0, 200, 255), 2)

        else:
            if self.is_mouse_down:
                self.mouse.release(Button.left)
                self.is_mouse_down = False

            status_text = "MOUSE MODE (READY)"
            status_color = (150, 150, 150)
            cv2.circle(frame, tip_px, 10, (150, 150, 150), 1)

        return status_text, status_color
