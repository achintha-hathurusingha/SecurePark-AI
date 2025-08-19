from flask import Flask, render_template, Response, request, jsonify
import cv2
import json
import os
import numpy as np
import threading
from datetime import datetime
import base64
from vidgear.gears import CamGear
from parking import ParkingManagement, ParkingPtsSelection

app = Flask(__name__, static_folder='static', template_folder='templates')

# Global variables
stream = None
parking_manager = None
frame = None
is_monitoring = False
monitoring_thread = None
parking_data = {"Occupancy": 0, "Available": 0}
slots_status = {}

def load_parking_slots():
    """Load parking slots data from JSON file if it exists"""
    global slots_status
    try:
        if os.path.exists('bounding_boxes.json'):
            with open('bounding_boxes.json', 'r') as f:
                slots = json.load(f)
                # Initialize all slots as available
                for slot in slots:
                    slots_status[slot['slot_name']] = 'available'
            return True
        return False
    except Exception as e:
        print(f"Error loading parking slots: {e}")
        return False

def start_stream():
    """Initialize video stream"""
    global stream
    try:
        # You can use your YouTube stream or another source
        stream = CamGear(source='https://www.youtube.com/live/mwN6l3O1MNI?si=LrIkJFPAhztQ7LXT', 
                         stream_mode=True, logging=True).start()
        return True
    except Exception as e:
        print(f"Error starting stream: {e}")
        return False

def initialize_parking_manager():
    """Initialize the parking management system"""
    global parking_manager
    try:
        if os.path.exists('bounding_boxes.json'):
            parking_manager = ParkingManagement(
                model="yolov8n.pt",  # Use your model path
                classes=[2],  # Car class
                json_file="bounding_boxes.json"
            )
            return True
        return False
    except Exception as e:
        print(f"Error initializing parking manager: {e}")
        return False

def monitoring_loop():
    """Main monitoring loop that processes frames"""
    global frame, is_monitoring, stream, parking_manager, parking_data, slots_status
    
    count = 0
    while is_monitoring:
        try:
            # Read the frame
            img = stream.read()
            if img is None:
                continue
                
            count += 1
            if count % 2 != 0:
                continue
                
            # Resize for consistent display
            img = cv2.resize(img, (1020, 500))
            
            # Process with parking manager
            if parking_manager:
                img = parking_manager.process_data(img)
                # Update parking data and slot statuses
                parking_data = parking_manager.pr_info.copy()
                
                # Update individual slot statuses based on processed data
                # This requires custom code to map from parking_manager's data to slot statuses
                # For now, we'll use a simplified approach with random updates
                update_slot_statuses()
            
            # Convert for web display
            _, buffer = cv2.imencode('.jpg', img)
            frame = buffer.tobytes()
            
        except Exception as e:
            print(f"Error in monitoring loop: {e}")
            continue

def update_slot_statuses():
    """Update the status of individual parking slots"""
    global slots_status, parking_data
    
    # In a real implementation, you would extract this from the parking_manager results
    # For demo purposes, we'll simulate some occupied slots
    if os.path.exists('bounding_boxes.json'):
        with open('bounding_boxes.json', 'r') as f:
            slots = json.load(f)
            
        # Ensure we have the correct number of occupied slots
        occupied_count = parking_data["Occupancy"]
        available_count = parking_data["Available"]
        
        # Reset all slots to available first
        for slot in slots:
            slots_status[slot['slot_name']] = 'available'
        
        # Set some slots as occupied based on the occupied count
        for i, slot in enumerate(slots):
            if i < occupied_count:
                slots_status[slot['slot_name']] = 'occupied'

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/start_monitoring', methods=['POST'])
def start_monitoring():
    """Start the parking monitoring system"""
    global is_monitoring, monitoring_thread
    
    if is_monitoring:
        return jsonify({'status': 'already_running'})
    
    # Initialize the stream if not already
    if not stream:
        if not start_stream():
            return jsonify({'status': 'error', 'message': 'Failed to start video stream'})
    
    # Initialize parking manager if not already
    if not parking_manager:
        if not initialize_parking_manager():
            return jsonify({'status': 'error', 'message': 'Failed to initialize parking manager. Make sure bounding_boxes.json exists.'})
    
    # Start monitoring thread
    is_monitoring = True
    monitoring_thread = threading.Thread(target=monitoring_loop)
    monitoring_thread.daemon = True
    monitoring_thread.start()
    
    return jsonify({'status': 'success'})

@app.route('/stop_monitoring', methods=['POST'])
def stop_monitoring():
    """Stop the parking monitoring system"""
    global is_monitoring, stream
    
    is_monitoring = False
    
    if monitoring_thread:
        monitoring_thread.join(timeout=1.0)
    
    if stream:
        stream.stop()
        stream = None
    
    return jsonify({'status': 'success'})

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    def generate():
        global frame
        while True:
            if frame is not None:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/capture_frame', methods=['POST'])
def capture_frame():
    """Capture a single frame from the stream"""
    try:
        if not stream:
            if not start_stream():
                return jsonify({'status': 'error', 'message': 'Failed to start video stream'})
        
        # Capture frame
        img = stream.read()
        if img is None:
            return jsonify({'status': 'error', 'message': 'Failed to capture frame'})
        
        img = cv2.resize(img, (1020, 500))
        
        # Save the image
        filename = f"img_0.jpg"
        cv2.imwrite(filename, img)
        
        # Convert to base64 for display
        _, buffer = cv2.imencode('.jpg', img)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({
            'status': 'success',
            'message': f'Frame captured as {filename}',
            'image': f'data:image/jpeg;base64,{img_base64}'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Error capturing frame: {str(e)}'})

@app.route('/parking_status')
def parking_status():
    """Get current parking status"""
    global parking_data, slots_status
    
    # Ensure we have slot statuses
    if not slots_status:
        load_parking_slots()
    
    return jsonify({
        'stats': parking_data,
        'slots': slots_status
    })

@app.route('/setup_slots')
def setup_slots():
    """Render the setup page for defining parking slots"""
    return render_template('setup.html')

if __name__ == '__main__':
    # Load existing parking slots if available
    load_parking_slots()
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)