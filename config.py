"""Configuration for the MediaPipe Gesture Controller (Virtual Mouse)."""

# Webcam settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
WINDOW_TITLE = "Gesture Controller"

# MediaPipe Hands thresholds
MAX_NUM_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.6

# Normalized landmark distance thresholds (0.0 to 1.0 relative to frame)
PINCH_THRESHOLD = 0.055         # Thumb-to-finger touch distance
TWO_FINGER_TOUCH_DIST = 0.045   # Index-to-middle touch distance (double click)

# Cursor mapping & smoothing
FRAME_MARGIN = 0.15             # Active region inset fraction (reduces edge reach)
SMOOTHING_FACTOR = 0.25         # 0 < value <= 1 (lower = smoother, higher = faster)

# Timing & sensitivity
CLICK_COOLDOWN = 0.6            # Seconds between discrete clicks
SCROLL_SENSITIVITY = 180        # Vertical/horizontal scroll speed multiplier
BRIGHTNESS_SENSITIVITY = 120    # Brightness change per normalized hand delta
VOLUME_SENSITIVITY = 1.5        # Volume change per normalized hand delta
PINCH_AXIS_DEADZONE = 0.008     # Minimum movement delta to trigger pinch adjustments
