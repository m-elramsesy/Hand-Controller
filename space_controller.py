"""Space Mode Controller Module.

Detects closed fist gesture using hand landmark geometry
to trigger the Spacebar key for games such as the Chrome Dino Runner.
"""

import math
from typing import List, Tuple
from pynput.keyboard import Key, Controller as KeyboardController


def euclidean_dist(p1, p2) -> float:
    """Calculate Euclidean distance between two points."""
    return math.hypot(p1.x - p2.x, p1.y - p2.y)


class SpaceController:
    """Controller handling Spacebar triggering via fist gesture algorithm."""

    # Landmark pairs for 4 fingers (MCP, TIP)
    FINGER_PAIRS = [(5, 8), (9, 12), (13, 16), (17, 20)]

    def __init__(self):
        self.keyboard = KeyboardController()
        self.prev_fist = False

    def process(self, landmarks: List) -> Tuple[str, Tuple[int, int, int]]:
        """Process hand landmarks to trigger Spacebar on closed fist."""
        wrist = landmarks[0]

        # Count folded fingers relative to wrist
        folded_count = sum(
            euclidean_dist(landmarks[tip], wrist) < euclidean_dist(landmarks[mcp], wrist) * 1.25
            for mcp, tip in self.FINGER_PAIRS
        )

        is_fist = (folded_count >= 3)

        if is_fist:
            if not self.prev_fist:
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)
                status_text = "JUMP! [SPACE]"
                status_color = (0, 0, 255)
            else:
                status_text = "SPACE HELD"
                status_color = (0, 140, 255)
        else:
            status_text = "SPACE MODE (READY)"
            status_color = (0, 180, 0)

        self.prev_fist = is_fist
        return status_text, status_color
