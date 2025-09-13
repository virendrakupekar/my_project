License Plate Detection App – Environment Setup Instructions
===========================================================

1. Copy the Folder
------------------
Copy the `LicensePlateApp` folder to a location on the PC.

2. Create a Virtual Environment
-------------------------------
Windows:

cd LicensePlateApp
python -m venv venv
venv\Scripts\activate

Linux / Mac / WSL:

cd LicensePlateApp
python3 -m venv venv
source venv/bin/activate

3. Upgrade pip
--------------
pip install --upgrade pip setuptools wheel

4. Install Dependencies
-----------------------
pip install kivy==2.2.1
pip install pillow==10.0.0
pip install opencv-python==4.8.1.78
pip install ultralytics==8.0.134
pip install paddleocr==2.7.0
pip install numpy==1.27.0

Alternatively, if using requirements.txt:

pip install -r requirements.txt

5. Setup Scripts (Optional – One-Command Setup)
-----------------------------------------------

Linux / Mac / WSL – setup_environment.sh:

#!/bin/bash
echo "-------------------------------"
echo "License Plate App: Environment Setup"
echo "-------------------------------"
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel
echo "Installing required Python packages..."
pip install kivy==2.2.1 pillow==10.0.0 opencv-python==4.8.1.78 ultralytics==8.0.134 paddleocr==2.7.0 numpy==1.27.0
echo "-------------------------------"
echo "Setup complete!"
echo "To run the app, execute:"
echo "source venv/bin/activate"
echo "python main.py"
echo "-------------------------------"

Run in terminal:

chmod +x setup_environment.sh
./setup_environment.sh

Windows – setup_environment.bat:

@echo off
echo -------------------------------
echo License Plate App: Environment Setup
echo -------------------------------
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate
echo Upgrading pip...
pip install --upgrade pip setuptools wheel
echo Installing required Python packages...
pip install kivy==2.2.1 pillow==10.0.0 opencv-python==4.8.1.78 ultralytics==8.0.134 paddleocr==2.7.0 numpy==1.27.0
echo -------------------------------
echo Setup complete!
echo To run the app, execute:
echo call venv\Scripts\activate
echo python main.py
echo -------------------------------
pause

Run in CMD:

cd LicensePlateApp
setup_environment.bat

6. Run the App
--------------
python main.py

Instructions:

- Click Choose Image to select a local image.
- Click Use Camera to detect from webcam.
- Click Capture to capture the current frame.
- Click Show Logs to see previously detected plates.

7. Notes
--------
- Keep models/yolov8_license.pt in the models/ folder.
- Ensure the folder structure remains the same; paths in code are relative.
- Minimum plate length is set to 8 characters.

8. Troubleshooting
------------------
- If the camera doesn’t open: Make sure webcam is free and accessible.
- If dependencies fail to install: Upgrade pip:
  pip install --upgrade pip setuptools wheel
- Ensure Python version is >= 3.10.

