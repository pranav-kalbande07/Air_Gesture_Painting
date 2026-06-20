"""
canvas.py
---------
Manages the persistent drawing canvas (a NumPy array) and blending
it onto the live webcam frame.
"""

import cv2
import numpy as np
from datetime import datetime
import os


class Canvas:
    """
    A transparent overlay canvas on which we draw lines.

    The canvas is a BGR image of the same size as the webcam frame.
    Pixels that have never been drawn on are pure black (0,0,0)
    and are composited out when blending via a mask.
    """

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self._canvas = np.zeros((height, width, 3), dtype=np.uint8)
        self._prev_pt = None     # last fingertip position (for line drawing)
        self._hover_frames = 0   # frames spent hovering over a UI element

    # ------------------------------------------------------------------
    # Drawing primitives
    # ------------------------------------------------------------------

    def draw_line(self, pt, color, brush_size):
        """
        Draw a smooth line from the previous fingertip position to `pt`.
        If there is no previous point, just draw a circle at `pt`.
        """
        if self._prev_pt is None:
            cv2.circle(self._canvas, pt, brush_size, color, -1)
        else:
            cv2.line(self._canvas, self._prev_pt, pt, color, brush_size * 2,
                     lineType=cv2.LINE_AA)
            # Round caps
            cv2.circle(self._canvas, pt, brush_size, color, -1)
        self._prev_pt = pt

    def lift_pen(self):
        """Call when the finger is not in draw mode to reset the stroke."""
        self._prev_pt = None

    def clear(self):
        """Wipe the entire canvas."""
        self._canvas[:] = 0
        self._prev_pt = None

    # ------------------------------------------------------------------
    # Compositing
    # ------------------------------------------------------------------

    def blend_onto(self, frame, alpha=0.85):
        """
        Blend the canvas onto `frame` and return the result.
        Only painted pixels (non-black) are composited.
        """
        # Create a mask of painted pixels
        gray = cv2.cvtColor(self._canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray, 5, 255, cv2.THRESH_BINARY)
        mask_inv = cv2.bitwise_not(mask)

        # Background = frame where canvas is empty
        bg = cv2.bitwise_and(frame, frame, mask=mask_inv)

        # Foreground = blended canvas where it has paint
        fg_canvas = cv2.bitwise_and(self._canvas, self._canvas, mask=mask)
        fg_frame  = cv2.bitwise_and(frame, frame, mask=mask)
        fg = cv2.addWeighted(fg_canvas, alpha, fg_frame, 1 - alpha, 0)

        return cv2.add(bg, fg)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self, directory="."):
        """Save the current canvas as a PNG and return the filename."""
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = os.path.join(directory, f"painting_{ts}.png")
        cv2.imwrite(fname, self._canvas)
        return fname

    # ------------------------------------------------------------------
    # Hover-selection helper
    # ------------------------------------------------------------------

    def register_hover(self):
        """Increment hover counter; returns True when threshold reached."""
        self._hover_frames += 1
        return self._hover_frames >= 20   # ~0.7 s at 30 fps

    def reset_hover(self):
        self._hover_frames = 0

    @property
    def raw(self):
        return self._canvas
