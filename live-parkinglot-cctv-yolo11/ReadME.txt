Smart Parking Management System - User Workflow
=============================================

This document provides the step-by-step workflow for using the Smart Parking Management System on a Raspberry Pi 4. Follow the instructions below to capture an image, define parking slots, and run the parking monitoring system.

---

Step 1: Capture the Image
-------------------------
1. Run the `img.py` script to capture an image from the live stream.
   Command: python img.py
2. The script will capture a single frame from the live stream and save it as `img_0.jpg` in the specified directory (e.g., C:/Users/User/Documents/PI mora/parking system/live-parkinglot-cctv-yolo11/).
3. You can change the save location by modifying the path in the `img.py` script if needed.

---

Step 2: Define Parking Slots
----------------------------
1. Run the `se.py` script to define parking slots on the captured image.
   Command: python se.py
2. A Tkinter window will open. Click "Upload Image" and select the captured image (`img_0.jpg`) from the directory where it was saved.
3. Click on the image to place four dots to define a parking slot. After placing four dots, a prompt will ask you to enter a slot name (e.g., A1, A2, etc.).
4. Repeat the process to define all desired parking slots.
5. Once done, click "Save" to generate the `bounding_boxes.json` file, which will store the parking slot coordinates and names.

---

Step 3: Run the Parking Monitoring System
-----------------------------------------
1. Run the `main.py` script to start monitoring the parking lot in real-time.
   Command: python main.py
2. The script will process the live stream, detect vehicles using the YOLOv11 model, and display the parking status (occupied or available) on the video feed.
3. The parking slots defined in `bounding_boxes.json` will be overlaid on the video, with occupied slots in red and available slots in green.
4. Press `Esc` to stop the script.

---

Project Status
--------------
This is an ongoing project, and I am still working on it. Currently, I have not connected Phase 01 and Phase 02 yet. Additionally, the UI needs to be modified for better user experience and functionality.

=============================================