# Automatic Number Plate Recognition (ANPR) – Python/Tkinter

A desktop ANPR system that detects license plates from webcam, videos, or images, reads the text using OCR, classifies vehicle type (Bike/Car/Truck by plate area heuristic), and stores detections in a local SQLite database. Built with Python, OpenCV, EasyOCR, and Tkinter.

## Features
- Live camera detection with on-screen bounding boxes and labels
- Process single image or an entire image folder (dataset)
- Read plates using EasyOCR, with validation and de-duplication window
- Optional video file processing
- Store detections to `vehicles.db` (SQLite) with time and location
- View and clear database from the GUI
- Multiple variants of the app available (`ANPR.py`, `Modified_ANPR_Code.py`, `new.py`, `modified_code`) for different pipelines/UX

## Repository Structure
- `ANPR.py`: Simple GUI variant with camera and image processing; EasyOCR-based plate read; stores to DB
- `new.py`: Alternative implementation with adaptive/morphology pipeline and dataset processing; GUI controls similar to others
- `GUI.py` and `main.py`: Minimal GUI scaffolding/demos
- `pyopen.py`: Example of loading a PyTorch model (not used by GUIs out-of-the-box)
- `vehicles.db`: SQLite database file created on first run

## Requirements
- Python 3.8+
- OS: Windows/macOS/Linux

Python packages:
- opencv-python
- easyocr
- numpy
- imutils
- pillow
- tkinter (built-in on Windows/macOS; on Linux, install via system package manager)

## Installation
```bash
# Create virtual environment (recommended)
python -m venv .venv
# Activate venv (Windows PowerShell)
. .venv\Scripts\Activate.ps1
# Or on cmd: .venv\Scripts\activate.bat
# Or on bash: source .venv/bin/activate

# Install dependencies
pip install opencv-python easyocr numpy imutils pillow
```
EasyOCR downloads language models on first use. The default language is English (`['en']`).

If Tkinter is missing on Linux:
```bash
# Debian/Ubuntu
sudo apt-get update && sudo apt-get install -y python3-tk
```

## Quick Start
Run one of the GUI apps below from the project directory.

### Option 1: Enhanced app (recommended)
```bash
python Modified_ANPR_Code.py
```
Capabilities:
- Start camera (searches indices), video file processing, image dataset import
- Advanced image enhancement and plate validation
- Prompts for location when processing single images

### Option 2: Simple app
```bash
python ANPR.py
```
Capabilities:
- Start/stop camera, process single image
- Stores detections with default location

### Option 3: Alternative pipeline
```bash
python new.py
```
Capabilities:
- Adaptive threshold + morphology pipeline, dataset processing, basic GUI controls

### Another single-file variant
```bash
python modified_code
```
Note: This file has no extension in this repo snapshot but is a Python script. If double-clicking doesn’t work, run it as:
```bash
python modified_code
```

## How It Works
- Detection: contour-based plate candidate search with geometry checks; some variants add image enhancement and aspect ratio filtering
- OCR: EasyOCR reads text from detected regions
- Validation: cleans OCR text, regex-validates plate formats, and suppresses duplicates within a time window
- Vehicle Type: heuristic based on detected plate bounding-box area (Bike/Car/Truck)
- Storage: results saved into SQLite `vehicles.db` with schema `(id, plate_number, vehicle_type, timestamp, location)`

## Database
The database is created automatically on first run.
- File: `vehicles.db`
- Table: `vehicles(id INTEGER PRIMARY KEY AUTOINCREMENT, plate_number TEXT, vehicle_type TEXT, timestamp DATETIME, location TEXT)`
- View entries from the GUI via “View/Check Database”
- Clear entries via “Clear Database” (also resets autoincrement)

## CLI/GUI Usage Tips
- Camera: If the default camera index fails, `Modified_ANPR_Code.py` cycles through indices 0..2
- Video: Use “Start Video” to select a video file (`.mp4`, `.avi`)
- Image: Use “Process Single Image” to run OCR on one image; detection results are shown and stored
- Dataset: Use “Insert Dataset” to pick a folder; all `.jpg/.jpeg/.png` files are processed

## Troubleshooting
- EasyOCR model download fails: ensure internet access on first run or pre-download model cache
- No camera detected: ensure webcam permissions; try different indices in the enhanced app
- Poor OCR accuracy: use higher-resolution inputs; try the enhanced variant; ensure good lighting
- Missing Tkinter: install `python3-tk` (Linux) or use a standard Python installer with Tk on Windows/macOS
- GPU: EasyOCR can use GPU if available (`gpu=True` in some variants); if CUDA isn’t installed, set to CPU or remove the flag

## Screenshots (optional)
Add screenshots to a `docs/` folder and reference them here, for example:
```
![Live detection](docs/live_detection.png)
![Database view](docs/database_view.png)
```

## Notes
- Plate format regex in `Modified_ANPR_Code.py` uses an Indian-style example: `^[A-Z]{2}[0-9]{2}[A-Z]{2}[0-9]{4}$`. Adjust as needed for your region.
- Vehicle classification is heuristic; for accuracy, integrate a trained detector/classifier.
- `pyopen.py` demonstrates loading a PyTorch model; it isn’t wired into the GUI.

## License
Specify a license of your choice (e.g., MIT) in a `LICENSE` file.

## Acknowledgements
- OpenCV, EasyOCR, Tkinter, Pillow, Imutils
- Community examples and documentation for ANPR and OCR pipelines
