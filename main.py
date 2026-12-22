"""Real-time Gesture Controller using MediaPipe Hands, OpenCV and PyAutoGUI."""

import cv2
import mediapipe as mp
from config import (
    BRIGHTNESS_SENSITIVITY,
    CAMERA_INDEX,
    FRAME_HEIGHT,
    FRAME_WIDTH,
    MAX_NUM_HANDS,
    MIN_DETECTION_CONFIDENCE,
    MIN_TRACKING_CONFIDENCE,
    PINCH_AXIS_DEADZONE,
    SCROLL_SENSITIVITY,
    VOLUME_SENSITIVITY,
    WINDOW_TITLE,
)
from gesture_classifier import classify_hand_gesture
from system_controls import SystemController


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam. Check CAMERA_INDEX in config.py.")

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        max_num_hands=MAX_NUM_HANDS,
        min_detection_confidence=MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=MIN_TRACKING_CONFIDENCE,
    )

    controller = SystemController()

    prev_right_pinch = None
    prev_left_pinch = None
    status_text = "Idle"

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flip frame horizontally for natural mirror interaction
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        right_result = None
        left_result = None

        if results.multi_hand_landmarks and results.multi_handedness:
            for hand_lms, handedness in zip(
                results.multi_hand_landmarks, results.multi_handedness
            ):
                label = handedness.classification[0].label  # "Right" or "Left"
                mp_draw.draw_landmarks(
                    frame,
                    hand_lms,
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=3),
                    mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2),
                )
                parsed = classify_hand_gesture(hand_lms, label)
                if label == "Right":
                    right_result = parsed
                else:
                    left_result = parsed

        # --- Left Hand: Pinch Scrolling ---
        if left_result and left_result["gesture"] == "LEFT_PINCH":
            pt = left_result["point"]
            if prev_left_pinch is not None:
                dx = pt[0] - prev_left_pinch[0]
                dy = prev_left_pinch[1] - pt[1]
                if abs(dy) > PINCH_AXIS_DEADZONE:
                    controller.scroll_vertical(int(dy * SCROLL_SENSITIVITY))
                    status_text = "Scroll Vertical"
                elif abs(dx) > PINCH_AXIS_DEADZONE:
                    controller.scroll_horizontal(int(dx * SCROLL_SENSITIVITY))
                    status_text = "Scroll Horizontal"
            prev_left_pinch = pt
        else:
            prev_left_pinch = None

        # --- Right Hand: Cursor, Clicks, Drag, Brightness, Volume ---
        if right_result:
            gesture = right_result["gesture"]
            pt = right_result["point"]

            if gesture != "RIGHT_PINCH":
                prev_right_pinch = None

            if gesture == "DRAG":
                controller.start_drag()
                if pt:
                    controller.move_cursor(pt[0], pt[1])
                status_text = "Drag & Drop"
            else:
                controller.stop_drag()

                if gesture == "STOP":
                    status_text = "Stopped (Open Palm)"

                elif gesture == "MOVE" and pt:
                    cx, cy = int(pt[0] * FRAME_WIDTH), int(pt[1] * FRAME_HEIGHT)
                    cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1)
                    controller.move_cursor(pt[0], pt[1])
                    status_text = "Cursor Moving"

                elif gesture == "LEFT_CLICK":
                    if controller.left_click():
                        status_text = "Left Click"

                elif gesture == "RIGHT_CLICK":
                    if controller.right_click():
                        status_text = "Right Click"

                elif gesture == "DOUBLE_CLICK":
                    if controller.double_click():
                        status_text = "Double Click"

                elif gesture == "RIGHT_PINCH" and pt:
                    if prev_right_pinch is not None:
                        dx = pt[0] - prev_right_pinch[0]
                        dy = prev_right_pinch[1] - pt[1]

                        if abs(dx) > abs(dy) and abs(dx) > PINCH_AXIS_DEADZONE:
                            val = controller.adjust_brightness(dx * BRIGHTNESS_SENSITIVITY)
                            status_text = (
                                f"Brightness: {val}%" if val is not None else "Brightness N/A"
                            )
                        elif abs(dy) > abs(dx) and abs(dy) > PINCH_AXIS_DEADZONE:
                            val = controller.adjust_volume(dy * VOLUME_SENSITIVITY)
                            status_text = (
                                f"Volume: {val}%" if val is not None else "Volume N/A"
                            )
                    prev_right_pinch = pt
        else:
            controller.stop_drag()
            prev_right_pinch = None
            if not (left_result and left_result["gesture"] == "LEFT_PINCH"):
                status_text = "Idle"

        cv2.putText(
            frame,
            f"{status_text} | [Q] Quit",
            (10, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2,
        )

        cv2.imshow(WINDOW_TITLE, frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    controller.stop_drag()
    hands.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
