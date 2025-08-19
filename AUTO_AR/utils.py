import google.generativeai as genai
from flask import Flask, request, render_template, send_from_directory, jsonify, Response
import os
import json
import re
import cv2
import numpy as np
from PIL import Image
import io
from vidgear.gears import CamGear
import time
from config import GEMINI_API_KEY, GEMINI_MODEL, UPLOAD_FOLDER, vehicle_count, base_dir

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(GEMINI_MODEL)

# Load OpenCV's pre-trained Haar cascade for license plate detection
plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_russian_plate_number.xml')

# Manage vehicle.json and vehicle_count
def initialize_vehicle_count(selected_dir):
    global vehicle_count, base_dir
    base_dir = selected_dir
    vehicle_json_path = os.path.join(base_dir, "vehicle.json")
    
    if os.path.exists(vehicle_json_path):
        with open(vehicle_json_path, 'r') as f:
            data = json.load(f)
            vehicle_count = data.get("vehicle_count")
    else:
        vehicle_count = 0
        with open(vehicle_json_path, 'w') as f:
            json.dump({"vehicle_count": vehicle_count}, f, indent=4)
    return vehicle_count

# Upload images and save to vehicle_(vehicle_count) folder
def save_uploaded_images(files):
    global vehicle_count
    folder_name = f"vehicle_{vehicle_count}"
    folder_path = os.path.join(UPLOAD_FOLDER, folder_name)
    os.makedirs(folder_path, exist_ok=True)
    
    image_paths = []
    for i, file in enumerate(files, 1):
        if file and allowed_file(file.filename):
            filename = f"vehicle_{vehicle_count}_image{i}.jpg"
            file_path = os.path.join(folder_path, filename)
            file.save(file_path)
            image_paths.append(file_path)
    
    return image_paths

# Select best image using OpenCV
def calculate_sharpness(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()

def calculate_edges(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    return np.sum(edges) / (gray.shape[0] * gray.shape[1])

def detect_license_plate(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    plates = plate_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 40))
    if len(plates) > 0:
        x, y, w, h = plates[0]
        return image[y:y+h, x:x+w], (x, y, w, h)
    return None, None

def select_best_image(image_paths):
    best_score = 0
    best_image_path = None
    best_plate = None
    
    detected_images = []
    for img_path in image_paths:
        image = cv2.imread(img_path)
        if image is not None:
            plate, _ = detect_license_plate(image)
            if plate is not None:
                detected_images.append((image, img_path))
    
    images_to_consider = detected_images if detected_images else [(cv2.imread(p), p) for p in image_paths if cv2.imread(p) is not None]
    
    if not images_to_consider:
        return None, None
    
    for image, img_path in images_to_consider:
        sharpness = calculate_sharpness(image)
        edge_clarity = calculate_edges(image)
        score = sharpness * 0.7 + edge_clarity * 0.3
        if score > best_score:
            best_score = score
            best_image_path = img_path
            best_plate, _ = detect_license_plate(image)
    
    return best_image_path, best_plate

# Gemini API functions
def analyze_vehicle_image(image_path):
    img = Image.open(image_path)
    prompt = """
    Analyze this vehicle image and return ONLY the following JSON format:
    {"model": "vehicle model name", "color": "vehicle color", "width": "vehicle width in meters"}
    """
    response = model.generate_content([img, prompt])
    response_text = response.text.strip()
    
    json_match = re.search(r'({.*?})', response_text, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(1))
    return {"error": "No valid JSON found"}

def analyze_license_plate(plate_image_path):
    img = Image.open(plate_image_path)
    prompt = """
    Analyze this license plate image and return ONLY the following JSON format:
    {"number": "license plate number"}
    """
    response = model.generate_content([img, prompt])
    response_text = response.text.strip()
    
    json_match = re.search(r'({.*?})', response_text, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(1))
    return {"error": "No valid JSON found"}

# Helper function
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}

# Get all vehicle details
def get_all_vehicle_details():
    global vehicle_count
    vehicles = []
    for i in range(vehicle_count):
        folder = f"vehicle_{i}"
        spec_path = os.path.join(UPLOAD_FOLDER, folder, "vehicle_spec.json")
        image_path = os.path.join(UPLOAD_FOLDER, folder, f"vehicle_{i}_image1.jpg")
        plate_path = os.path.join(UPLOAD_FOLDER, folder, "number_plate.jpg")
        
        if os.path.exists(spec_path):
            with open(spec_path, 'r') as f:
                spec_data = json.load(f)
            vehicles.append({
                "id": i,
                "image": f"/{image_path}" if os.path.exists(image_path) else None,
                "plate": f"/{plate_path}" if os.path.exists(plate_path) else None,
                "details": spec_data
            })
    return vehicles

# CCTV Streaming Functions
def generate_frames():
    global captured_image_path
    stream = CamGear(source='https://www.youtube.com/live/mwN6l3O1MNI?si=LrIkJFPAhztQ7LXT', stream_mode=True, logging=True).start()
    
    while True:
        frame = stream.read()
        if frame is None:
            break
        frame = cv2.resize(frame, (1020, 500))
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    stream.stop()

def capture_frame():
    global captured_image_path
    stream = CamGear(source='https://www.youtube.com/live/mwN6l3O1MNI?si=LrIkJFPAhztQ7LXT', stream_mode=True, logging=True).start()
    frame = stream.read()
    if frame is not None:
        frame = cv2.resize(frame, (1020, 500))
        capture_path = os.path.join(UPLOAD_FOLDER, f"captured_frame_{int(time.time())}.jpg")
        cv2.imwrite(capture_path, frame)
        captured_image_path = f"/{capture_path}"
    stream.stop()
    return captured_image_path