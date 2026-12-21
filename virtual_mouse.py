
import math
import time
import cv2
import mediapipe as mp
import pyautogui

try:
    import screen_brightness_control as sbc
except ImportError:
    sbc = None

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume_ctrl = cast(interface, POINTER(IAudioEndpointVolume))
except Exception:
    volume_ctrl = None

pyautogui.FAILSAFE = False
SCREEN_W, SCREEN_H = pyautogui.size()

PINCH_THRESHOLD = 0.045
CLICK_COOLDOWN = 0.45
SMOOTHING = 5.0
SCROLL_SENSITIVITY = 250


class GestureController:
    def __init__(self, camera_index=0):
        self.cap = cv2.VideoCapture(camera_index)
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

        self.prev_x, self.prev_y = SCREEN_W / 2, SCREEN_H / 2
        self.last_click_time = 0.0
        self.dragging = False
        self.prev_right_pinch = None
        self.prev_left_pinch = None

    @staticmethod
    def _dist(p1, p2):
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    @staticmethod
    def _fingers_up(lm, hand_label):
        fingers = []
        if hand_label == "Right":
            fingers.append(lm[4].x < lm[3].x)
        else:
            fingers.append(lm[4].x > lm[3].x)

        tips = [8, 12, 16, 20]
        pips = [6, 10, 14, 18]
        for tip, pip in zip(tips, pips):
            fingers.append(lm[tip].y < lm[pip].y)
        return fingers

    def _adjust_brightness(self, dx):
        if sbc is None or abs(dx) < 0.01:
            return
        try:
            current = sbc.get_brightness(display=0)
            if isinstance(current, list):
                current = current[0]
            new_val = int(max(0, min(100, current + dx * 200)))
            sbc.set_brightness(new_val, display=0)
        except Exception:
            pass

    def _adjust_volume(self, dy):
        if volume_ctrl is None or abs(dy) < 0.01:
            return
        try:
            current = volume_ctrl.GetMasterVolumeLevelScalar()
            new_val = max(0.0, min(1.0, current - dy * 2.0))
            volume_ctrl.SetMasterVolumeLevelScalar(new_val, None)
        except Exception:
            pass

    def _handle_right_hand(self, lm):
        fingers = self._fingers_up(lm, "Right")
        thumb_tip, index_tip, middle_tip = lm[4], lm[8], lm[12]
        now = time.time()

        if all(fingers):
            if self.dragging:
                pyautogui.mouseUp()
                self.dragging = False
            self.prev_right_pinch = None
            return "Stop Cursor"

        if not any(fingers[1:]):
            mid_x = int(lm[9].x * SCREEN_W)
            mid_y = int(lm[9].y * SCREEN_H)
            if not self.dragging:
                pyautogui.mouseDown()
                self.dragging = True
            pyautogui.moveTo(mid_x, mid_y)
            return "Drag and Drop"
        elif self.dragging:
            pyautogui.mouseUp()
            self.dragging = False

        if self._dist(thumb_tip, index_tip) < PINCH_THRESHOLD and fingers[2] and fingers[3]:
            cx, cy = (thumb_tip.x + index_tip.x) / 2, (thumb_tip.y + index_tip.y) / 2
            action = "Brightness / Volume Control"
            if self.prev_right_pinch is not None:
                dx = cx - self.prev_right_pinch[0]
                dy = cy - self.prev_right_pinch[1]
                if abs(dx) >= abs(dy):
                    self._adjust_brightness(dx)
                    action = "Brightness Control"
                else:
                    self._adjust_volume(dy)
                    action = "Volume Control"
            self.prev_right_pinch = (cx, cy)
            return action
        else:
            self.prev_right_pinch = None

        if fingers[1] and fingers[2] and not fingers[3] and not fingers[4]:
            if self._dist(index_tip, middle_tip) < PINCH_THRESHOLD:
                if now - self.last_click_time > CLICK_COOLDOWN:
                    pyautogui.doubleClick()
                    self.last_click_time = now
                return "Double Click"

            if self._dist(index_tip, thumb_tip) < PINCH_THRESHOLD:
                if now - self.last_click_time > CLICK_COOLDOWN:
                    pyautogui.click(button="left")
                    self.last_click_time = now
                return "Left Click"

            if self._dist(middle_tip, thumb_tip) < PINCH_THRESHOLD:
                if now - self.last_click_time > CLICK_COOLDOWN:
                    pyautogui.click(button="right")
                    self.last_click_time = now
                return "Right Click"

            mid_x = ((index_tip.x + middle_tip.x) / 2) * SCREEN_W
            mid_y = ((index_tip.y + middle_tip.y) / 2) * SCREEN_H
            curr_x = self.prev_x + (mid_x - self.prev_x) / SMOOTHING
            curr_y = self.prev_y + (mid_y - self.prev_y) / SMOOTHING
            pyautogui.moveTo(curr_x, curr_y)
            self.prev_x, self.prev_y = curr_x, curr_y
            return "Cursor Moving"

        return "Idle"

    def _handle_left_hand(self, lm):
        thumb_tip, index_tip = lm[4], lm[8]
        if self._dist(thumb_tip, index_tip) < PINCH_THRESHOLD:
            cx, cy = (thumb_tip.x + index_tip.x) / 2, (thumb_tip.y + index_tip.y) / 2
            if self.prev_left_pinch is not None:
                dx = cx - self.prev_left_pinch[0]
                dy = cy - self.prev_left_pinch[1]
                if abs(dy) > 0.008:
                    pyautogui.scroll(int(-dy * SCROLL_SENSITIVITY))
                if abs(dx) > 0.008:
                    pyautogui.hscroll(int(dx * SCROLL_SENSITIVITY))
            self.prev_left_pinch = (cx, cy)
            return "Scrolling"
        self.prev_left_pinch = None
        return "Idle"

    def run(self):
        try:
            while self.cap.isOpened():
                ok, frame = self.cap.read()
                if not ok:
                    break

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = self.hands.process(rgb)

                status = "No Hand"
                if result.multi_hand_landmarks and result.multi_handedness:
                    for hand_lm, handedness in zip(
                        result.multi_hand_landmarks, result.multi_handedness
                    ):
                        label = handedness.classification[0].label
                        self.mp_draw.draw_landmarks(
                            frame, hand_lm, self.mp_hands.HAND_CONNECTIONS
                        )
                        if label == "Right":
                            status = self._handle_right_hand(hand_lm.landmark)
                        else:
                            status = self._handle_left_hand(hand_lm.landmark)

                cv2.putText(
                    frame,
                    f"Action: {status}",
                    (12, 32),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                )
                cv2.imshow("Gesture Controller", frame)
                if cv2.waitKey(1) & 0xFF == 27:
                    break
        finally:
            self.cap.release()
            cv2.destroyAllWindows()


if __name__ == "__main__":
    GestureController(camera_index=0).run()
