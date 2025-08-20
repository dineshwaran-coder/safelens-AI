"""
SafeLens - Real-time Violence Detection System
A comprehensive CCTV violence detection system using YOLOv8
"""

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import time
import winsound
import os
from datetime import datetime
from ultralytics import YOLO
import logging
from PIL import Image, ImageTk
from alert_manager import AlertManager
from violence_detector import ViolenceDetector
from config import MODEL_PATH, CUSTOM_MODEL_PATH

class SafeLensApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SafeLens - Violence Detection System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        # Initialize variables
        self.cap = None
        self.is_running = False
        self.detection_thread = None
        self.detector = None
        self.violence_threshold = 0.6
        self.alert_cooldown = 5  # seconds
        self.last_alert_time = 0
        self.detection_count = 0
        self.total_frames = 0
        
        # Setup logging
        self.setup_logging()
        
        # Load YOLOv8 model
        self.load_model()
        
        # Create GUI
        self.create_gui()
        
        # Violence detection keywords (for custom training)
        self.violence_classes = ['fight', 'violence', 'assault', 'weapon', 'gun', 'knife']
        
        # Initialize Alert Manager
        self.alert_manager = AlertManager()
        
    def setup_logging(self):
        """Setup logging for the application"""
        if not os.path.exists('logs'):
            os.makedirs('logs')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'logs/safelens_{datetime.now().strftime("%Y%m%d")}.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_model(self):
        """Load the ViolenceDetector with the model specified in config.py."""
        try:
            model_to_load = CUSTOM_MODEL_PATH if os.path.exists(CUSTOM_MODEL_PATH) else MODEL_PATH
            self.logger.info(f"Loading model: {model_to_load}")
            self.detector = ViolenceDetector(model_path=model_to_load)
            self.logger.info("Violence detector loaded successfully")
            self.status_var.set("Model loaded successfully")
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            messagebox.showerror("Error", f"Failed to load model: {e}")
            
    def create_gui(self):
        """Create the main GUI interface"""
        # Variables
        self.status_var = tk.StringVar(value="Ready")
        self.camera_var = tk.StringVar(value="0")
        self.threshold_var = tk.DoubleVar(value=0.6)
        self.detection_var = tk.StringVar(value="0")
        self.fps_var = tk.StringVar(value="0")
        
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="SafeLens - Violence Detection System", 
                              font=('Arial', 20, 'bold'), fg='#ecf0f1', bg='#2c3e50')
        title_label.pack(pady=(0, 20))
        
        # Control Panel
        control_frame = tk.LabelFrame(main_frame, text="Control Panel", 
                                     font=('Arial', 12, 'bold'), fg='#ecf0f1', bg='#34495e')
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Camera selection
        tk.Label(control_frame, text="Camera Source:", fg='#ecf0f1', bg='#34495e').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        camera_entry = tk.Entry(control_frame, textvariable=self.camera_var, width=10)
        camera_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Threshold setting
        tk.Label(control_frame, text="Detection Threshold:", fg='#ecf0f1', bg='#34495e').grid(row=0, column=2, padx=5, pady=5, sticky='w')
        threshold_scale = tk.Scale(control_frame, from_=0.1, to=1.0, resolution=0.1, 
                                  orient=tk.HORIZONTAL, variable=self.threshold_var, bg='#34495e', fg='#ecf0f1')
        threshold_scale.grid(row=0, column=3, padx=5, pady=5)
        
        # Control buttons
        button_frame = tk.Frame(control_frame, bg='#34495e')
        button_frame.grid(row=1, column=0, columnspan=4, pady=10)
        
        self.start_btn = tk.Button(button_frame, text="Start Detection", command=self.start_detection,
                                  bg='#27ae60', fg='white', font=('Arial', 10, 'bold'), width=15)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(button_frame, text="Stop Detection", command=self.stop_detection, 
                                 bg='#e74c3c', fg='white', font=('Arial', 10, 'bold'), width=15, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.test_alert_btn = tk.Button(button_frame, text="Test Alert", command=self.test_alert,
                                       bg='#f39c12', fg='white', font=('Arial', 10, 'bold'), width=15)
        self.test_alert_btn.pack(side=tk.LEFT, padx=5)

        # --- SMS Recipient Management Panel ---
        sms_frame = tk.LabelFrame(main_frame, text="SMS Alert Recipients", 
                                     font=('Arial', 12, 'bold'), fg='#ecf0f1', bg='#34495e')
        sms_frame.pack(fill=tk.X, pady=10, padx=5)

        self.recipients_listbox = tk.Listbox(sms_frame, bg='#2c3e50', fg='#ecf0f1', selectbackground='#1abc9c', height=4)
        self.recipients_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.populate_recipients_list()

        sms_control_frame = tk.Frame(sms_frame, bg='#34495e')
        sms_control_frame.pack(side=tk.LEFT, padx=(0, 5), pady=5)

        self.new_recipient_var = tk.StringVar()
        recipient_entry = tk.Entry(sms_control_frame, textvariable=self.new_recipient_var, width=20)
        recipient_entry.pack(pady=(0, 5))

        add_btn = tk.Button(sms_control_frame, text="Add Number", command=self.add_recipient)
        add_btn.pack(fill=tk.X)

        remove_btn = tk.Button(sms_control_frame, text="Remove Selected", command=self.remove_recipient)
        remove_btn.pack(fill=tk.X, pady=5)

        # Video display frame
        video_frame = tk.LabelFrame(main_frame, text="Live Feed", 
                                   font=('Arial', 12, 'bold'), fg='#ecf0f1', bg='#34495e')
        video_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.video_label = tk.Label(video_frame, bg='black', text="No Video Feed", 
                                   fg='white', font=('Arial', 16))
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status panel
        status_frame = tk.LabelFrame(main_frame, text="Status Information", 
                                    font=('Arial', 12, 'bold'), fg='#ecf0f1', bg='#34495e')
        status_frame.pack(fill=tk.X)
        
        # Status labels
        status_info_frame = tk.Frame(status_frame, bg='#34495e')
        status_info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(status_info_frame, text="Status:", fg='#ecf0f1', bg='#34495e', font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w')
        tk.Label(status_info_frame, textvariable=self.status_var, fg='#2ecc71', bg='#34495e').grid(row=0, column=1, sticky='w', padx=(5, 20))
        
        tk.Label(status_info_frame, text="Detections:", fg='#ecf0f1', bg='#34495e', font=('Arial', 10, 'bold')).grid(row=0, column=2, sticky='w')
        tk.Label(status_info_frame, textvariable=self.detection_var, fg='#e74c3c', bg='#34495e').grid(row=0, column=3, sticky='w', padx=(5, 20))
        
        tk.Label(status_info_frame, text="FPS:", fg='#ecf0f1', bg='#34495e', font=('Arial', 10, 'bold')).grid(row=0, column=4, sticky='w')
        tk.Label(status_info_frame, textvariable=self.fps_var, fg='#3498db', bg='#34495e').grid(row=0, column=5, sticky='w', padx=(5, 0))
        
    def start_detection(self):
        """Start the violence detection process"""
        if self.is_running:
            self.logger.warning("Detection is already running.")
            return

        try:
            source = self.camera_var.get()
            try:
                source = int(source)
            except ValueError:
                pass  # Keep as string for IP camera URL

            self.cap = cv2.VideoCapture(source)
            if not self.cap.isOpened():
                raise Exception(f"Could not open camera source: {source}")

            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.status_var.set("Detection running...")

            # Start detection in a new thread
            self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
            self.detection_thread.start()
            self.logger.info("Violence detection started.")

        except Exception as e:
            self.logger.error(f"Error starting detection: {e}")
            messagebox.showerror("Error", f"Failed to start detection: {e}")
            self.is_running = False
            
    def detection_loop(self):
        """Run the violence detection loop"""
        fps_counter = 0
        fps_start_time = time.time()
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            self.total_frames += 1
            fps_counter += 1
            
            # Use the advanced ViolenceDetector
            is_violence, violence_score, detections = self.detector.detect_violence(frame)
            
            # Annotate the frame with detections
            self.annotate_frame(frame, detections, violence_score)
            
            # Update FPS
            if fps_counter >= 30:  # Update FPS every 30 frames
                fps = fps_counter / (time.time() - fps_start_time)
                self.fps_var.set(f"{fps:.1f}")
                fps_counter = 0
                fps_start_time = time.time()
            
            # Convert frame for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_pil = frame_pil.resize((800, 600), Image.Resampling.LANCZOS)
            frame_tk = ImageTk.PhotoImage(frame_pil)
            
            # Update GUI in main thread
            self.root.after(0, self.update_video_display, frame_tk)
            
            if is_violence:
                self.trigger_alert()
                
        if self.cap:
            self.cap.release()
            
    def annotate_frame(self, frame, detections, violence_score):
        """Draw detection boxes and violence score on the frame."""
        for det in detections:
            x1, y1, x2, y2 = map(int, det['bbox'])
            confidence = det['confidence']
            label = f"{det['class_name']} {confidence:.2f}"
            color = (0, 255, 0) # Green for normal objects
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        # Display overall violence score
        score_text = f"Violence Score: {violence_score:.2f}"
        color = (0, 0, 255) if violence_score > self.violence_threshold else (255, 255, 255)
        cv2.putText(frame, score_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2, cv2.LINE_AA)
        
    def trigger_alert(self, is_test=False):
        """Trigger violence detection alert"""
        current_time = time.time()

        # Check cooldown period, unless it's a test
        if not is_test and (current_time - self.last_alert_time < self.alert_cooldown):
            return

        self.last_alert_time = current_time
        self.detection_count += 1
        self.detection_var.set(str(self.detection_count))

        # Log the detection
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"VIOLENCE DETECTED at {timestamp}"
        self.logger.warning(log_message)

        # --- Trigger All Alerts ---
        # 1. Play sound
        self.play_alert_sound()

        # 2. Show GUI message
        self.root.after(0, self.show_alert_message, timestamp)

        # 3. Send Email Alert
        email_subject = "[SafeLens] Violence Alert!"
        email_body = f"Violence was detected by SafeLens at {timestamp}. Please review the footage immediately."
        self.alert_manager.send_alert('email', subject=email_subject, body=email_body)

        # 4. Send Webhook Alert
        webhook_payload = {
            'event': 'violence_detected',
            'timestamp': timestamp,
            'message': 'Immediate attention required: Violence detected on camera feed.'
        }
        self.alert_manager.send_alert('webhook', payload=webhook_payload)

        # 5. Send SMS Alert
        sms_body = f"SafeLens Alert: Violence detected at {timestamp}."
        self.alert_manager.send_alert('sms', body=sms_body)
        
    def play_alert_sound(self):
        """Play alert sound"""
        try:
            # Play system beep
            winsound.Beep(1000, 1000)  # 1000Hz for 1 second
        except Exception as e:
            self.logger.error(f"Error playing alert sound: {e}")
            
    def show_alert_message(self, timestamp):
        """Show alert message to user"""
        alert_msg = f"⚠️ VIOLENCE DETECTED! ⚠️\n\nTime: {timestamp}\nImmediate attention required!"
        messagebox.showwarning("Violence Alert", alert_msg)
        
    def test_alert(self):
        """Test the alert system"""
        self.logger.info("Testing all alert systems...")
        self.trigger_alert(is_test=True)
        
    def update_video_display(self, frame_tk):
        """Update video display in GUI"""
        self.video_label.config(image=frame_tk, text="")
        self.video_label.image = frame_tk  # Keep a reference
        
    def stop_detection(self):
        """Stop the violence detection process gracefully."""
        if not self.is_running:
            self.logger.warning("Detection is not running.")
            return

        self.is_running = False
        self.status_var.set("Stopping detection...")
        self.logger.info("Stop signal sent to detection thread.")

        # Wait for the thread to finish gracefully
        if self.detection_thread and self.detection_thread.is_alive():
            self.detection_thread.join(timeout=5.0)  # Wait up to 5 seconds

        # The detection_loop should have released the camera, but as a final check:
        if self.cap and self.cap.isOpened():
            self.cap.release()
            self.logger.warning("Camera was not released by thread, forced release.")

        # Clear the video display
        self.video_label.config(image='', text="No Video Feed")
        self.video_label.image = ''

        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_var.set("Detection stopped. Ready.")
        self.logger.info("Violence detection stopped successfully.")
        
    def populate_recipients_list(self):
        """Clear and populate the recipients listbox from the AlertManager."""
        self.recipients_listbox.delete(0, tk.END)
        if hasattr(self.alert_manager, 'recipient_phone_numbers'):
            for recipient in self.alert_manager.recipient_phone_numbers:
                self.recipients_listbox.insert(tk.END, recipient)

    def add_recipient(self):
        """Add a new recipient from the entry field."""
        new_number = self.new_recipient_var.get().strip()
        if not new_number:
            messagebox.showwarning("Input Error", "Phone number cannot be empty.")
            return
        
        if not new_number.startswith('+') or not new_number[1:].isdigit():
            messagebox.showwarning("Input Error", "Invalid format. Use +CountryCodeNumber (e.g., +15551234567).")
            return

        if self.alert_manager.add_recipient(new_number):
            self.populate_recipients_list()
            self.new_recipient_var.set("")
        else:
            messagebox.showinfo("Info", f"{new_number} is already in the list.")

    def remove_recipient(self):
        """Remove the selected recipient from the list."""
        selected_indices = self.recipients_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("Selection Error", "Please select a phone number to remove.")
            return

        selected_number = self.recipients_listbox.get(selected_indices[0])
        if self.alert_manager.remove_recipient(selected_number):
            self.populate_recipients_list()

    def on_closing(self):
        """Handle window closing event gracefully."""
        self.logger.info("Application closing signal received.")
        if self.is_running:
            self.stop_detection()

        self.root.destroy()

def main():
    root = tk.Tk()
    app = SafeLensApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
