# Virtual Mouse Using Hand Gesture Recognition

A bare-hand **Gesture Controller** built with **MediaPipe Hands**, **OpenCV** and **PyAutoGUI**. It tracks 21 3D hand landmarks in real time via a standard webcam and maps gestures to desktop mouse actions, scrolling, system brightness and volume.

## Structure
1. `requirements.txt` – Python dependencies
2. `config.py` – Camera, MediaPipe, smoothing, and sensitivity settings
3. `system_controls.py` – PyAutoGUI mouse actions, Windows volume (`pycaw`), and brightness control
4. `gesture_classifier.py` – Landmark feature extraction and gesture classification
5. `main.py` – Main webcam loop and `Gesture Controller` window
6. `README.md` – Setup and gesture guide
