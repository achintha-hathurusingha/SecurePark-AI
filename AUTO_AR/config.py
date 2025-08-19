import os

# Flask app configuration
UPLOAD_FOLDER = 'static/uploads'

# Gemini API configuration
GEMINI_API_KEY = "AIzaSyBN0m_tf8r03PmmUJ1sFBXIswIqWvjRggI"
GEMINI_MODEL = 'gemini-2.0-flash'

# Global variables
vehicle_count = 0
base_dir = ""
captured_image_path = None  # To store the latest captured image path

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
