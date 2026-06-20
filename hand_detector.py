"""
hand_detector.py
----------------
Handles all MediaPipe hand tracking and finger/gesture detection.
"""

import cv2
import mediapipe as mp


class HandDetector:
    """
    Wraps MediaPipe Hands for easy landmark access and gesture detection.

    Tip landmark IDs for each finger:
        Thumb  → 4
        Index  → 8
        Middle → 12
        Ring   → 16
        Pinky  → 20
    """

    # Tip and PIP (second joint) landmark indices for each finger
    TIP_IDS = [4, 8, 12, 16, 20]
    PIP_IDS = [3, 6, 10, 14, 18]   # one joint below the tip

    def __init__(self, max_hands=1, detection_confidence=0.8, tracking_confidence=0.8):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

        self.landmarks = []   # raw landmark list for current frame
        self.results = None

    # ------------------------------------------------------------------
    # Core detection
    # ------------------------------------------------------------------

    def find_hands(self, frame, draw=True):
        """
        Process a BGR frame. Optionally draw skeleton on the frame.
        Returns the frame (with or without skeleton overlay).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb)
        self.landmarks = []

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        frame,
                        hand_lms,
                        self.mp_hands.HAND_CONNECTIONS,
                        self.mp_styles.get_default_hand_landmarks_style(),
                        self.mp_styles.get_default_hand_connections_style(),
                    )

                h, w, _ = frame.shape
                lm_list = []
                for lm in hand_lms.landmark:
                    lm_list.append((int(lm.x * w), int(lm.y * h)))
                self.landmarks = lm_list

        return frame

    # ------------------------------------------------------------------
    # Landmark accessors
    # ------------------------------------------------------------------

    def get_landmark(self, idx):
        """Return (x, y) pixel coords of a specific landmark, or None."""
        if self.landmarks and 0 <= idx < len(self.landmarks):
            return self.landmarks[idx]
        return None

    def index_tip(self):
        """Pixel coords of the index finger tip (landmark 8)."""
        return self.get_landmark(8)

    # ------------------------------------------------------------------
    # Finger state detection
    # ------------------------------------------------------------------

    def fingers_up(self):
        """
        Return a list of 5 booleans [thumb, index, middle, ring, pinky].
        True  = finger is extended/up.
        False = finger is curled/down.
        """
        if not self.landmarks:
            return [False] * 5

        fingers = []

        # --- Thumb: compare x-coords (horizontal movement) ---
        # Left hand: tip must be to the LEFT of PIP
        # We use a simple horizontal check regardless of handedness
        tip_x = self.landmarks[self.TIP_IDS[0]][0]
        pip_x = self.landmarks[self.PIP_IDS[0]][0]
        fingers.append(tip_x < pip_x)   # works for right hand (mirrored feed)

        # --- Four fingers: tip y must be ABOVE (smaller y) their PIP ---
        for i in range(1, 5):
            tip_y = self.landmarks[self.TIP_IDS[i]][1]
            pip_y = self.landmarks[self.PIP_IDS[i]][1]
            fingers.append(tip_y < pip_y)

        return fingers

    # ------------------------------------------------------------------
    # Gesture helpers
    # ------------------------------------------------------------------

    def is_drawing_mode(self):
        """Index finger up, middle finger down → draw."""
        f = self.fingers_up()
        return f[1] and not f[2]

    def is_hover_mode(self):
        """Index AND middle fingers up → hover / select (no drawing)."""
        f = self.fingers_up()
        return f[1] and f[2]

    def is_clear_gesture(self):
        """All five fingers up → clear canvas."""
        return all(self.fingers_up())

    def is_fist(self):
        """All fingers down → fist (could be used for undo/hold)."""
        return not any(self.fingers_up())

    def hand_detected(self):
        return bool(self.landmarks)
