"""System volume, screen brightness and PyAutoGUI mouse controller."""

import time
import numpy as np
import pyautogui
from config import CLICK_COOLDOWN, FRAME_MARGIN, SMOOTHING_FACTOR

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

# Optional Windows brightness control
try:
    import screen_brightness_control as sbc
except Exception:
    sbc = None

# Optional Windows master volume control via pycaw
try:
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    _PYCAW_AVAILABLE = True
except Exception:
    _PYCAW_AVAILABLE = False


class SystemController:
    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()
        self.curr_x = self.screen_w / 2
        self.curr_y = self.screen_h / 2
        self.last_click_time = 0.0
        self.dragging = False

        self.volume_interface = None
        if _PYCAW_AVAILABLE:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                self.volume_interface = cast(interface, POINTER(IAudioEndpointVolume))
            except Exception:
                self.volume_interface = None

    def _map_to_screen(self, norm_x: float, norm_y: float) -> tuple[float, float]:
        x = np.interp(norm_x, (FRAME_MARGIN, 1.0 - FRAME_MARGIN), (0, self.screen_w))
        y = np.interp(norm_y, (FRAME_MARGIN, 1.0 - FRAME_MARGIN), (0, self.screen_h))
        return float(x), float(y)

    def move_cursor(self, norm_x: float, norm_y: float) -> None:
        target_x, target_y = self._map_to_screen(norm_x, norm_y)
        self.curr_x += (target_x - self.curr_x) * SMOOTHING_FACTOR
        self.curr_y += (target_y - self.curr_y) * SMOOTHING_FACTOR
        pyautogui.moveTo(self.curr_x, self.curr_y)

    def _can_click(self) -> bool:
        return (time.time() - self.last_click_time) >= CLICK_COOLDOWN

    def left_click(self) -> bool:
        if self._can_click():
            pyautogui.click(button="left")
            self.last_click_time = time.time()
            return True
        return False

    def right_click(self) -> bool:
        if self._can_click():
            pyautogui.click(button="right")
            self.last_click_time = time.time()
            return True
        return False

    def double_click(self) -> bool:
        if self._can_click():
            pyautogui.doubleClick()
            self.last_click_time = time.time()
            return True
        return False

    def start_drag(self) -> None:
        if not self.dragging:
            pyautogui.mouseDown(button="left")
            self.dragging = True

    def stop_drag(self) -> None:
        if self.dragging:
            pyautogui.mouseUp(button="left")
            self.dragging = False

    def scroll_vertical(self, amount: int) -> None:
        if amount != 0:
            pyautogui.scroll(amount)

    def scroll_horizontal(self, amount: int) -> None:
        if amount != 0:
            pyautogui.hscroll(amount)

    def adjust_brightness(self, delta: float) -> int | None:
        if sbc is None:
            return None
        try:
            current = sbc.get_brightness(display=0)
            curr_val = current[0] if isinstance(current, list) else int(current)
            new_val = int(np.clip(curr_val + delta, 0, 100))
            sbc.set_brightness(new_val, display=0)
            return new_val
        except Exception:
            return None

    def adjust_volume(self, delta: float) -> int | None:
        if self.volume_interface is None:
            return None
        try:
            current = self.volume_interface.GetMasterVolumeLevelScalar()
            new_val = float(np.clip(current + delta, 0.0, 1.0))
            self.volume_interface.SetMasterVolumeLevelScalar(new_val, None)
            return int(round(new_val * 100))
        except Exception:
            return None
