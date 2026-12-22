# Virtual Mouse Using Hand Gesture Recognition

A bare-hand **Gesture Controller** built with **MediaPipe Hands**, **OpenCV** and **PyAutoGUI**. It tracks 21 3D hand landmarks in real time via a standard webcam and maps gestures to desktop mouse actions, scrolling, system brightness and volume.

## Project Structure
1. `.gitignore` – Ignores cache and virtual environment files
2. `requirements.txt` – Python dependencies
3. `config.py` – Camera, MediaPipe, smoothing, and sensitivity settings
4. `system_controls.py` – PyAutoGUI mouse actions, Windows volume (`pycaw`), and brightness control
5. `gesture_classifier.py` – Landmark feature extraction and gesture classification
6. `main.py` – Main webcam loop and `Gesture Controller` window
7. `README.md` – Setup and gesture guide

## Setup
```bash
git clone <your-repo-url>
cd virtual-mouse-hand-gesture
pip install -r requirements.txt
