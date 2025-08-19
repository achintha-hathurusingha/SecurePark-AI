import cv2
import time
from vidgear.gears import CamGear
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import numpy as np

class LiveStreamApp:
    def __init__(self, window, window_title, video_source='https://www.youtube.com/live/RO7Sjry1X5A?si=XTVWHz9pPpYe4SiJ'):
        self.window = window
        self.window.title(window_title)
        
        # Initialize video stream
        self.stream = CamGear(source=video_source, stream_mode=True, logging=True).start()
        self.save_path = "C:/Users/User/Documents/PI mora/parking system/live-parkinglot-cctv-yolo11/"
        
        # Create UI elements
        self.canvas = tk.Canvas(window, width=1020, height=500)
        self.canvas.pack(pady=10)
        
        # Buttons frame
        btn_frame = tk.Frame(window)
        btn_frame.pack(pady=10)
        
        self.btn_capture = tk.Button(btn_frame, text="Capture Image", command=self.capture, width=15)
        self.btn_capture.pack(side=tk.LEFT, padx=5)
        
        self.btn_save = tk.Button(btn_frame, text="Save Image", command=self.save_image, width=15, state='disabled')
        self.btn_save.pack(side=tk.LEFT, padx=5)
        
        self.btn_directory = tk.Button(btn_frame, text="Select Save Directory", command=self.select_directory, width=20)
        self.btn_directory.pack(side=tk.LEFT, padx=5)
        
        # Label for directory
        self.dir_label = tk.Label(window, text=f"Save directory: {self.save_path}")
        self.dir_label.pack(pady=5)
        
        self.cpt = 0
        self.current_frame = None
        
        # Start video update
        self.update()
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.window.mainloop()
    
    def update(self):
        # Read frame from stream
        frame = self.stream.read()
        if frame is not None:
            # Resize frame
            frame = cv2.resize(frame, (1020, 500))
            # Convert to RGB for Tkinter
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # Convert to ImageTk format
            self.photo = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
            # Update canvas
            self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)
        
        # Schedule next update
        self.window.after(10, self.update)
    
    def capture(self):
        # Capture current frame
        frame = self.stream.read()
        if frame is not None:
            self.current_frame = cv2.resize(frame, (1020, 500))
            self.btn_save.config(state='normal')
            print(f"Image {self.cpt} captured")
    
    def save_image(self):
        if self.current_frame is not None:
            # Save the captured frame
            filename = f"img_{self.cpt}.jpg"
            full_path = f"{self.save_path}{filename}"
            cv2.imwrite(full_path, self.current_frame)
            print(f"Image saved to: {full_path}")
            self.cpt += 1
            self.btn_save.config(state='disabled')
    
    def select_directory(self):
        # Open directory selection dialog
        new_path = filedialog.askdirectory()
        if new_path:
            self.save_path = new_path + "/"
            self.dir_label.config(text=f"Save directory: {self.save_path}")
            print(f"Save directory changed to: {self.save_path}")
    
    def on_closing(self):
        # Clean up when closing
        self.stream.stop()
        self.window.destroy()

# Create and run the application
if __name__ == "__main__":
    root = tk.Tk()
    app = LiveStreamApp(root, "Live Stream Capture")