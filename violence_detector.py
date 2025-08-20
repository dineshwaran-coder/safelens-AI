"""
Advanced Violence Detection Module for SafeLens
Implements sophisticated violence detection algorithms
"""

import cv2
import numpy as np
from ultralytics import YOLO
from collections import deque
import logging
from datetime import datetime
import json
from config import *

class ViolenceDetector:
    def __init__(self, model_path=MODEL_PATH, temporal_window=5):
        """Initialize the violence detector with a YOLOv8 model."""
        self.model = YOLO(model_path)
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # Temporal consistency buffer
        self.score_history = deque(maxlen=temporal_window)
        self.temporal_window = temporal_window
        self.person_tracker = {}
        self.frame_count = 0
        self.logger = logging.getLogger(__name__)
        
    def detect_violence(self, frame):
        """
        Main violence detection method
        Returns: (is_violence, confidence, details)
        """
        results = self.model(frame, verbose=False)
        
        # Extract detections
        detections = self.extract_detections(results)
        
        # Analyze for violence indicators
        violence_score = self.analyze_violence_indicators(detections, frame)
        
        # Final score calculation for the current frame
        current_violence_score = violence_score
        
        # --- Temporal Smoothing ---
        self.score_history.append(current_violence_score)
        
        # Calculate the smoothed score (average of the history)
        smoothed_score = np.mean(self.score_history)
        
        # The buffer needs to be full to make a reliable decision
        if len(self.score_history) < self.temporal_window:
            is_violence = False
        else:
            is_violence = smoothed_score > VIOLENCE_CONFIDENCE_THRESHOLD  # Use smoothed score for the final decision
        
        return is_violence, smoothed_score, detections
    
    def extract_detections(self, results):
        """Extract and format detection results"""
        detections = []
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    detection = {
                        'class_id': int(box.cls[0]),
                        'class_name': self.model.names[int(box.cls[0])],
                        'confidence': float(box.conf[0]),
                        'bbox': box.xyxy[0].tolist(),
                        'center': self.get_bbox_center(box.xyxy[0].tolist())
                    }
                    detections.append(detection)
        
        return detections
    
    def analyze_violence_indicators(self, detections, frame):
        """Analyze detections for violence indicators"""
        violence_score = 0.0
        
        # 1. Weapon detection
        weapon_score = self.detect_weapons(detections)
        violence_score += weapon_score * 0.4
        
        # 2. Person behavior analysis
        person_score = self.analyze_person_behavior(detections)
        violence_score += person_score * 0.3
        
        # 3. Motion analysis
        motion_score = self.analyze_motion(frame)
        violence_score += motion_score * 0.2
        
        # 4. Crowd analysis
        crowd_score = self.analyze_crowd_behavior(detections)
        violence_score += crowd_score * 0.1
        
        return min(violence_score, 1.0)  # Cap at 1.0
    
    def detect_weapons(self, detections):
        """Detect weapons in the frame"""
        weapon_classes = ['knife', 'gun', 'weapon', 'scissors', 'baseball bat']
        weapon_score = 0.0
        
        for detection in detections:
            if any(weapon in detection['class_name'].lower() for weapon in weapon_classes):
                weapon_score = max(weapon_score, detection['confidence'])
        
        return weapon_score
    
    def analyze_person_behavior(self, detections):
        """Analyze person behavior for violence indicators"""
        persons = [d for d in detections if d['class_name'] == 'person']
        
        if len(persons) < 2:
            return 0.0
        
        # Check for close proximity (potential fighting)
        proximity_score = self.check_person_proximity(persons)
        
        # Check for rapid movement (if tracking is available)
        movement_score = self.check_rapid_movement(persons)
        
        return max(proximity_score, movement_score)
    
    def check_person_proximity(self, persons):
        """Check if people are in close proximity (potential fighting)"""
        if len(persons) < 2:
            return 0.0
        
        proximity_threshold = 100  # pixels
        close_pairs = 0
        total_pairs = 0
        
        for i in range(len(persons)):
            for j in range(i + 1, len(persons)):
                person1_center = persons[i]['center']
                person2_center = persons[j]['center']
                
                distance = np.sqrt(
                    (person1_center[0] - person2_center[0])**2 + 
                    (person1_center[1] - person2_center[1])**2
                )
                
                total_pairs += 1
                if distance < proximity_threshold:
                    close_pairs += 1
        
        return close_pairs / total_pairs if total_pairs > 0 else 0.0
    
    def check_rapid_movement(self, persons):
        """Check for rapid movement patterns"""
        # This would require frame-to-frame tracking
        # For now, return 0 (placeholder for future implementation)
        return 0.0
    
    def analyze_motion(self, frame):
        """Analyze overall motion in the frame"""
        # Convert to grayscale for motion detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Store previous frame for motion detection
        if not hasattr(self, 'prev_frame'):
            self.prev_frame = gray
            return 0.0
        
        # Calculate frame difference
        frame_diff = cv2.absdiff(self.prev_frame, gray)
        
        # Threshold the difference
        _, thresh = cv2.threshold(frame_diff, 30, 255, cv2.THRESH_BINARY)
        
        # Calculate motion intensity
        motion_pixels = cv2.countNonZero(thresh)
        total_pixels = frame.shape[0] * frame.shape[1]
        motion_ratio = motion_pixels / total_pixels
        
        # Update previous frame
        self.prev_frame = gray
        
        # Return motion score (high motion might indicate violence)
        return min(motion_ratio * 2, 1.0)  # Scale and cap at 1.0
    
    def analyze_crowd_behavior(self, detections):
        """Analyze crowd behavior for violence indicators"""
        persons = [d for d in detections if d['class_name'] == 'person']
        person_count = len(persons)
        
        if person_count < PERSON_COUNT_THRESHOLD:
            return 0.0
        
        # More people might indicate higher chance of violence
        crowd_score = min((person_count - 2) / 10, 0.5)  # Scale crowd size
        
        return crowd_score
    
    def get_bbox_center(self, bbox):
        """Get center point of bounding box"""
        x1, y1, x2, y2 = bbox
        return [(x1 + x2) / 2, (y1 + y2) / 2]
    
    def update_history(self, violence_score, detections):
        """Update detection history"""
        self.frame_count += 1
        
        history_entry = {
            'frame': self.frame_count,
            'timestamp': datetime.now().isoformat(),
            'violence_score': violence_score,
            'detection_count': len(detections),
            'person_count': len([d for d in detections if d['class_name'] == 'person'])
        }
        
        self.detection_history.append(history_entry)
        
        # Keep only recent history
        if len(self.detection_history) > MAX_DETECTION_HISTORY:
            self.detection_history.pop(0)
    
    def get_statistics(self):
        """Get detection statistics"""
        if not self.detection_history:
            return {}
        
        recent_scores = [h['violence_score'] for h in self.detection_history[-30:]]
        
        return {
            'total_frames': self.frame_count,
            'avg_violence_score': np.mean(recent_scores),
            'max_violence_score': np.max(recent_scores),
            'violence_detections': len([s for s in recent_scores if s > VIOLENCE_CONFIDENCE_THRESHOLD])
        }
    
    def save_detection_log(self, filepath):
        """Save detection history to file"""
        try:
            with open(filepath, 'w') as f:
                json.dump(self.detection_history, f, indent=2)
            self.logger.info(f"Detection log saved to {filepath}")
        except Exception as e:
            self.logger.error(f"Error saving detection log: {e}")

class AlertManager:
    def __init__(self):
        self.last_alert_time = 0
        self.alert_count = 0
        self.logger = logging.getLogger(__name__)
    
    def should_trigger_alert(self, violence_score):
        """Determine if alert should be triggered"""
        current_time = datetime.now().timestamp()
        
        # Check cooldown period
        if current_time - self.last_alert_time < ALERT_COOLDOWN_SECONDS:
            return False
        
        # Check if violence score exceeds threshold
        return violence_score > VIOLENCE_CONFIDENCE_THRESHOLD
    
    def trigger_alert(self, violence_score, detections):
        """Trigger violence alert"""
        self.last_alert_time = datetime.now().timestamp()
        self.alert_count += 1
        
        alert_data = {
            'timestamp': datetime.now().isoformat(),
            'violence_score': violence_score,
            'alert_id': self.alert_count,
            'detections': len(detections)
        }
        
        self.logger.warning(f"VIOLENCE ALERT #{self.alert_count}: Score={violence_score:.2f}")
        
        return alert_data
