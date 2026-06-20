"""
ui.py
-----
Draws the toolbar (color palette + brush size + eraser + clear button)
and handles hit-testing for finger hovering over UI elements.
"""

import cv2
import numpy as np


# ── Color palette entries: (name, BGR) ────────────────────────────────
COLORS = [
    ("Red",    (0,   0,   255)),
    ("Orange", (0,  140,  255)),
    ("Yellow", (0,  220,  220)),
    ("Green",  (0,  200,   80)),
    ("Cyan",   (220, 200,   0)),
    ("Blue",   (230,  80,   0)),
    ("Purple", (180,  30, 160)),
    ("Pink",   (180, 100, 220)),
    ("White",  (255, 255, 255)),
]

ERASER_COLOR = (0, 0, 0)   # draw black on the canvas = erase

TOOLBAR_HEIGHT = 80        # px reserved at the top of the frame
SWATCH_MARGIN  = 10        # gap between swatches
BRUSH_SIZES    = [5, 10, 18, 28]   # selectable brush radii


class Toolbar:
    """
    Renders and handles interaction for the top toolbar.

    Layout (left → right):
      [color swatches] | [brush sizes] | [CLEAR button]
    """

    def __init__(self, frame_w, frame_h):
        self.fw = frame_w
        self.fh = frame_h

        # Compute swatch rectangles
        num = len(COLORS) + 1    # +1 for eraser
        swatch_w = (frame_w // 2) // num
        self.swatches = []        # list of (x1,y1,x2,y2, bgr, label)

        x = SWATCH_MARGIN
        for name, bgr in COLORS:
            y1, y2 = SWATCH_MARGIN, TOOLBAR_HEIGHT - SWATCH_MARGIN
            self.swatches.append((x, y1, x + swatch_w - 4, y2, bgr, name))
            x += swatch_w

        # Eraser swatch
        y1, y2 = SWATCH_MARGIN, TOOLBAR_HEIGHT - SWATCH_MARGIN
        self.swatches.append((x, y1, x + swatch_w - 4, y2, ERASER_COLOR, "Eraser"))

        # Brush size buttons (center area)
        self.brush_rects = []
        bx = frame_w // 2 + SWATCH_MARGIN
        for size in BRUSH_SIZES:
            box_w = 52
            by1, by2 = SWATCH_MARGIN, TOOLBAR_HEIGHT - SWATCH_MARGIN
            self.brush_rects.append((bx, by1, bx + box_w, by2, size))
            bx += box_w + 6

        # Clear button (far right)
        cbw, cbh = 80, TOOLBAR_HEIGHT - SWATCH_MARGIN * 2
        self.clear_rect = (frame_w - cbw - SWATCH_MARGIN, SWATCH_MARGIN,
                           frame_w - SWATCH_MARGIN, SWATCH_MARGIN + cbh)

        # State
        self.active_color = COLORS[0][1]
        self.active_brush = BRUSH_SIZES[1]
        self.hover_target  = None    # name of element under finger

    # ------------------------------------------------------------------

    def draw(self, frame, active_color, active_brush):
        """Draw the toolbar onto `frame` in-place."""
        # Semi-transparent toolbar background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.fw, TOOLBAR_HEIGHT), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        # Draw color swatches
        for (x1, y1, x2, y2, bgr, label) in self.swatches:
            cv2.rectangle(frame, (x1, y1), (x2, y2), bgr, -1)
            # White border for selected; thin gray for others
            if bgr == active_color:
                cv2.rectangle(frame, (x1 - 2, y1 - 2), (x2 + 2, y2 + 2), (255, 255, 255), 3)
            else:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (160, 160, 160), 1)

            if label == "Eraser":
                cv2.putText(frame, "E", (x1 + 4, y2 - 8),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        # Draw brush size buttons
        for (x1, y1, x2, y2, size) in self.brush_rects:
            cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
            color = (255, 255, 255) if size == active_brush else (120, 120, 120)
            cv2.circle(frame, (cx, cy), size // 2, color, -1)
            if size == active_brush:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
            else:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (80, 80, 80), 1)

        # Clear button
        cx1, cy1, cx2, cy2 = self.clear_rect
        cv2.rectangle(frame, (cx1, cy1), (cx2, cy2), (0, 60, 180), -1)
        cv2.rectangle(frame, (cx1, cy1), (cx2, cy2), (100, 140, 255), 2)
        cv2.putText(frame, "CLEAR", (cx1 + 6, cy2 - 14),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        # Divider line below toolbar
        cv2.line(frame, (0, TOOLBAR_HEIGHT), (self.fw, TOOLBAR_HEIGHT), (80, 80, 80), 1)

    # ------------------------------------------------------------------

    def hit_test(self, pt):
        """
        Given a fingertip pixel (x, y), return what was hovered:
            ('color', bgr)
            ('brush', size)
            ('clear', None)
            None  → nothing hit
        """
        if pt is None:
            return None
        x, y = pt
        if y > TOOLBAR_HEIGHT:
            return None   # below toolbar

        for (x1, y1, x2, y2, bgr, label) in self.swatches:
            if x1 <= x <= x2 and y1 <= y <= y2:
                return ('color', bgr)

        for (x1, y1, x2, y2, size) in self.brush_rects:
            if x1 <= x <= x2 and y1 <= y <= y2:
                return ('brush', size)

        cx1, cy1, cx2, cy2 = self.clear_rect
        if cx1 <= x <= cx2 and cy1 <= y <= cy2:
            return ('clear', None)

        return None
