# Eye-Control-Mouse (Refactored)

Structure:

- `eye/` - package for eye-based control. Use `start_gui()` to launch the GUI.
- `hand/` - package for hand-based control. Use `start_hand()` to start the hand control loop.
- `main.py` - root CLI launcher: `python main.py eye` or `python main.py hand`.
Note: code is available under `src/` now. Use `from src.eye import start_gui` or run `python main.py eye`.

Quick start

1. Create a virtual environment (recommended):

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run:

```bash
python main.py eye
# or
python main.py hand
```

Notes

- The `eye` package uses MediaPipe Face Mesh and `pyautogui` for cursor control. It includes a simple calibration, smoothing and blink-based click detection.
- The `hand` package uses MediaPipe Hands and (optionally) `autopy` for more robust mouse control. If `autopy` is not available it will still run but with a fallback screen size.
- GUI is kept import-safe: importing packages won't open windows automatically.

License: keep original licenses for upstream code. This repository refactors structure and organization only.
