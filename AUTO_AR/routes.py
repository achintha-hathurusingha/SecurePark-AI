from flask import Flask, request, render_template, send_from_directory, jsonify, Response
from config import UPLOAD_FOLDER, vehicle_count, base_dir, captured_image_path
from utils import (initialize_vehicle_count, save_uploaded_images, select_best_image,
                  analyze_vehicle_image, analyze_license_plate, get_all_vehicle_details,
                  generate_frames, capture_frame)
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

def init_routes(app):
    @app.route('/', methods=['GET', 'POST'])
    def index():
        global vehicle_count, base_dir
        if request.method == 'POST':
            if 'directory' in request.form:
                selected_dir = request.form['directory']
                initialize_vehicle_count(selected_dir)
                return jsonify({"status": "Directory selected", "vehicle_count": vehicle_count})
        if not base_dir:
            initialize_vehicle_count(os.getcwd())
        return render_template('index.html', vehicle_count=vehicle_count)

    @app.route('/assign', methods=['GET', 'POST'])
    def assign_vehicle():
        global vehicle_count, base_dir
        if request.method == 'POST':
            if 'images' in request.files:
                files = request.files.getlist('images')
                if not files or all(not f for f in files):
                    return render_template('assign.html', error="No files uploaded")
                
                image_paths = save_uploaded_images(files)
                best_image_path, best_plate = select_best_image(image_paths)
                
                if best_image_path:
                    folder_name = f"vehicle_{vehicle_count}"
                    plate_path = os.path.join(UPLOAD_FOLDER, folder_name, "number_plate.jpg")
                    if best_plate is not None:
                        cv2.imwrite(plate_path, best_plate)
                    
                    vehicle_data = analyze_vehicle_image(best_image_path)
                    plate_data = analyze_license_plate(plate_path) if os.path.exists(plate_path) else {"number": "Not detected"}
                    
                    spec_data = {**vehicle_data, **plate_data}
                    spec_path = os.path.join(UPLOAD_FOLDER, folder_name, "vehicle_spec.json")
                    with open(spec_path, 'w') as f:
                        json.dump(spec_data, f, indent=4)
                    
                    vehicle_count += 1
                    with open(os.path.join(base_dir, "vehicle.json"), 'w') as f:
                        json.dump({"vehicle_count": vehicle_count}, f, indent=4)
                    
                    return render_template('assign.html', 
                                        best_image=f"/{best_image_path}",
                                        plate_image=f"/{plate_path}" if os.path.exists(plate_path) else None,
                                        vehicle_data=vehicle_data,
                                        plate_data=plate_data)
                return render_template('assign.html', error="No clear image found or all images invalid")
        return render_template('assign.html')

    @app.route('/vehicles')
    def show_vehicles():
        return render_template('vehicles.html', vehicles=get_all_vehicle_details())

    @app.route('/cctv')
    def cctv():
        global captured_image_path
        return render_template('cctv.html', captured_image=captured_image_path)

    @app.route('/video_feed')
    def video_feed():
        return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

    @app.route('/capture_frame', methods=['POST'])
    def capture_frame_route():
        captured_image = capture_frame()
        return jsonify({"captured_image": captured_image})

    @app.route('/static/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(UPLOAD_FOLDER, filename)