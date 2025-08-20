"""
SafeLens Configuration Settings
"""

# Model Configuration
MODEL_PATH = 'yolov8n.pt'  # YOLOv8 nano model for speed
CUSTOM_MODEL_PATH = 'models/violence_detection.pt'  # Path for custom trained model

# Detection Settings
DEFAULT_CONFIDENCE_THRESHOLD = 0.6
VIOLENCE_CONFIDENCE_THRESHOLD = 0.7
ALERT_COOLDOWN_SECONDS = 5

# Camera Settings
DEFAULT_CAMERA_SOURCE = 0  # Default webcam
RTSP_TEMPLATE = "rtsp://username:password@ip_address:port/stream"

# Alert Settings
BEEP_FREQUENCY = 1000  # Hz
BEEP_DURATION = 1000   # milliseconds
LOG_RETENTION_DAYS = 30

# --- Alerting Configuration ---
SMS_CONFIG = {
    'enabled': False,  # Set to True to enable SMS alerts
    'twilio_account_sid': 'ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',  # Your Twilio Account SID
    'twilio_auth_token': 'your_twilio_auth_token',          # Your Twilio Auth Token
    'twilio_phone_number': '+15017122661',                  # Your Twilio phone number
    # Recipient phone numbers are now managed in recipients.json
}

EMAIL_CONFIG = {
    'enabled': False,  # Set to True to enable email alerts
    'smtp_server': 'smtp.gmail.com',  # e.g., 'smtp.gmail.com'
    'smtp_port': 587,
    'smtp_username': 'your_email@gmail.com',
    'smtp_password': 'your_app_password',  # Use an app-specific password for services like Gmail
    'sender_email': 'your_email@gmail.com',
    'receiver_email': 'recipient_email@example.com',
}

# Webhook Alert Configuration (for SMS via Twilio, etc.)
WEBHOOK_CONFIG = {
    'enabled': False,  # Set to True to enable webhook alerts
    'url': 'https://your-webhook-url.com/path', # e.g., Twilio Function URL or IFTTT webhook
}

# Violence Detection Classes
VIOLENCE_CLASSES = [
    'fight', 'violence', 'assault', 'weapon', 'gun', 'knife', 
    'punch', 'kick', 'aggression', 'attack'
]

# Person detection thresholds for violence inference
PERSON_COUNT_THRESHOLD = 3  # Multiple people might indicate crowd violence
PERSON_CONFIDENCE_THRESHOLD = 0.8

# GUI Settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
VIDEO_DISPLAY_WIDTH = 800
VIDEO_DISPLAY_HEIGHT = 600

# Logging Configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'
LOG_FILE_PREFIX = 'safelens_'

# Performance Settings
FPS_UPDATE_INTERVAL = 30  # Update FPS every N frames
MAX_DETECTION_HISTORY = 100  # Keep last N detections in memory
