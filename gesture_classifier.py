"""Hand landmark feature extraction and gesture classification."""

import math
from config import PINCH_THRESHOLD, TWO_FINGER_TOUCH_DIST


# MediaPipe hand landmark indices
WRIST = 0
THUMB_TIP, THUMB_IP = 4, 3
INDEX_TIP, INDEX_PIP = 8, 6
MIDDLE_TIP, MIDDLE_PIP = 12, 10
RING_TIP, RING_PIP = 16, 14
PINKY_TIP, PINKY_PIP = 20, 18


def dist(lm1, lm2) -> float:
    return math.hypot(lm1.x - lm2.x, lm1.y - lm2.y)


def midpoint(lm1, lm2) -> tuple[float, float]:
    return (lm1.x + lm2.x) / 2.0, (lm1.y + lm2.y) / 2.0


def get_fingers_up(landmarks, hand_label: str) -> list[bool]:
    """Return [thumb, index, middle, ring, pinky] booleans for whether each finger is extended."""
    lm = landmarks.landmark

    # Because frame is horizontally flipped (mirror view), thumb X comparison depends on handedness
    if hand_label == "Right":
        thumb_up = lm[THUMB_TIP].x < lm[THUMB_IP].x
    else:
        thumb_up = lm[THUMB_TIP].x > lm[THUMB_IP].x

    index_up = lm[INDEX_TIP].y < lm[INDEX_PIP].y
    middle_up = lm[MIDDLE_TIP].y < lm[MIDDLE_PIP].y
    ring_up = lm[RING_TIP].y < lm[RING_PIP].y
    pinky_up = lm[PINKY_TIP].y < lm[PINKY_PIP].y

    return [thumb_up, index_up, middle_up, ring_up, pinky_up]


def classify_hand_gesture(landmarks, hand_label: str) -> dict:
    """Classify a single hand's landmarks into a gesture name and reference point."""
    lm = landmarks.landmark
    fingers = get_fingers_up(landmarks, hand_label)
    thumb_up, index_up, middle_up, ring_up, pinky_up = fingers

    d_thumb_index = dist(lm[THUMB_TIP], lm[INDEX_TIP])
    d_thumb_middle = dist(lm[THUMB_TIP], lm[MIDDLE_TIP])
    d_index_middle = dist(lm[INDEX_TIP], lm[MIDDLE_TIP])

    mid_im = midpoint(lm[INDEX_TIP], lm[MIDDLE_TIP])
    pinch_pt = midpoint(lm[THUMB_TIP], lm[INDEX_TIP])

    # Left hand: Pinch (Thumb + Index) -> Scrolling
    if hand_label == "Left":
        if d_thumb_index < PINCH_THRESHOLD:
            return {"gesture": "LEFT_PINCH", "point": pinch_pt}
        return {"gesture": "NONE", "point": None}

    # Right hand gestures (Table 6.1)
    # 5. Open palm (all 5 fingers visible) -> Stop cursor movement
    if all(fingers):
        return {"gesture": "STOP", "point": None}

    # 8. Closed fist (all fingers folded) -> Drag and drop
    if not index_up and not middle_up and not ring_up and not pinky_up:
        return {"gesture": "DRAG", "point": (lm[WRIST].x, lm[WRIST].y)}

    # 6 & 7. Right-hand pinch (Thumb + Index, other fingers open) -> Brightness / Volume
    if d_thumb_index < PINCH_THRESHOLD and (ring_up or pinky_up):
        return {"gesture": "RIGHT_PINCH", "point": pinch_pt}

    # 1, 2, 3, 4. Index + Middle active (V-gesture)
    if index_up and middle_up and not ring_up and not pinky_up:
        if d_thumb_index < PINCH_THRESHOLD:
            return {"gesture": "LEFT_CLICK", "point": mid_im}
        if d_thumb_middle < PINCH_THRESHOLD:
            return {"gesture": "RIGHT_CLICK", "point": mid_im}
        if d_index_middle < TWO_FINGER_TOUCH_DIST:
            return {"gesture": "DOUBLE_CLICK", "point": mid_im}
        return {"gesture": "MOVE", "point": mid_im}

    # Fallback pinch checks for left/right click when thumb touches index/middle
    if d_thumb_index < PINCH_THRESHOLD:
        return {"gesture": "LEFT_CLICK", "point": mid_im}
    if d_thumb_middle < PINCH_THRESHOLD:
        return {"gesture": "RIGHT_CLICK", "point": mid_im}

    return {"gesture": "NONE", "point": None}
