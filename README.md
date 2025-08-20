# SafeLens - Real-time Violence Detection System

![SafeLens Logo](https://img.shields.io/badge/SafeLens-Violence%20Detection-red?style=for-the-badge)

**SafeLens** is an advanced real-time violence detection system that monitors CCTV camera feeds using YOLOv8 deep learning technology. It automatically detects violent activities and alerts users with immediate notifications and audio alarms.

## 🚀 Features

- **Real-time Violence Detection**: Uses YOLOv8 for accurate object detection and violence recognition
- **Multi-Camera Support**: Works with webcams, IP cameras, and RTSP streams
- **Instant Alerts**: Immediate visual and audio notifications when violence is detected
- **User-friendly GUI**: Modern Tkinter-based interface with live video feed
- **Comprehensive Logging**: Detailed logs of all detections and system activities
- **Configurable Thresholds**: Adjustable detection sensitivity settings
- **Performance Monitoring**: Real-time FPS and detection statistics

## 🛠️ Technology Stack

### Core Technologies
- **YOLOv8 (Ultralytics)**: State-of-the-art object detection model
- **OpenCV**: Computer vision and video processing
- **Python 3.8+**: Main programming language
- **Tkinter**: GUI framework for desktop application
- **NumPy**: Numerical computations and array operations
- **PIL (Pillow)**: Image processing and display

### Detection Algorithms
- **Object Detection**: YOLOv8 for real-time object recognition
- **Motion Analysis**: Frame-to-frame motion detection
- **Proximity Analysis**: Person-to-person distance calculations
- **Weapon Detection**: Automatic weapon and dangerous object identification
- **Crowd Behavior Analysis**: Multi-person interaction assessment

### Alert System
- **Audio Alerts**: Windows system beep notifications
- **Visual Alerts**: Pop-up message boxes with timestamps
- **Logging System**: Comprehensive event logging with rotation
- **Cooldown Management**: Prevents alert spam with configurable intervals

## 📋 Requirements

### System Requirements
- **Operating System**: Windows 10/11 (primary), Linux/macOS (compatible)
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB, Recommended 8GB+
- **GPU**: Optional but recommended for better performance
- **Camera**: Webcam, IP camera, or RTSP stream access

### Python Dependencies
```
ultralytics==8.0.196    # YOLOv8 framework
opencv-python==4.8.1.78 # Computer vision library
numpy==1.24.3           # Numerical computations
Pillow==10.0.1          # Image processing
```

## 🚀 Installation & Setup

### 1. Clone or Download the Project
```bash
# If using git
git clone <repository-url>
cd safelens

# Or download and extract the ZIP file
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download YOLOv8 Model
The application will automatically download the YOLOv8 nano model on first run.

### 4. Run SafeLens
```bash
python safelens_main.py
```

## 🎯 Usage Guide

### Starting Detection
1. **Launch Application**: Run `python safelens_main.py`
2. **Configure Camera**: Enter camera source (0 for webcam, IP address for network cameras)
3. **Set Threshold**: Adjust detection sensitivity (0.1 - 1.0)
4. **Start Detection**: Click "Start Detection" button
5. **Monitor Feed**: Watch live video feed with real-time detection overlays

### Camera Sources
- **Webcam**: Use `0`, `1`, `2` for local cameras
- **IP Camera**: Use full URL like `http://192.168.1.100:8080/video`
- **RTSP Stream**: Use RTSP URL like `rtsp://username:password@ip:port/stream`

### Alert System
- **Visual Alerts**: Pop-up messages with timestamp and severity
- **Audio Alerts**: System beep sounds (1000Hz for 1 second)
- **Logging**: All alerts logged to `logs/safelens_YYYYMMDD.log`

## ⚙️ Configuration

### Detection Settings
- **Confidence Threshold**: Minimum confidence for object detection (default: 0.6)
- **Violence Threshold**: Minimum score for violence detection (default: 0.7)
- **Alert Cooldown**: Minimum time between alerts (default: 5 seconds)

### Violence Detection Criteria
- **Weapon Detection**: Knives, guns, and dangerous objects
- **Person Proximity**: Multiple people in close proximity
- **Motion Analysis**: Rapid or aggressive movements
- **Crowd Behavior**: Large groups with suspicious activity

## 📊 Performance Optimization

### For Better Performance
- Use YOLOv8 nano model (default) for speed
- Reduce video resolution if needed
- Use GPU acceleration if available
- Close unnecessary applications

### For Better Accuracy
- Use YOLOv8 medium or large models
- Increase confidence thresholds
- Train custom models on specific violence datasets
- Implement temporal analysis for action recognition

## 🔧 Advanced Features

### Custom Model Training
To train a custom violence detection model:
1. Collect and label violence detection dataset
2. Use Ultralytics YOLOv8 training pipeline
3. Replace model path in `config.py`
4. Adjust detection classes and thresholds

### API Integration
The system can be extended with:
- REST API for remote monitoring
- Database integration for alert storage
- Email/SMS notifications
- Mobile app connectivity

## 📝 Logging & Monitoring

### Log Files
- **Location**: `logs/safelens_YYYYMMDD.log`
- **Format**: Timestamp, Level, Message
- **Retention**: Configurable (default: 30 days)

### Monitoring Dashboard
- Real-time FPS counter
- Detection count statistics
- System status indicators
- Performance metrics

## 🚨 Important Notes

### Legal Considerations
- Ensure compliance with local privacy laws
- Obtain proper permissions for camera monitoring
- Follow data protection regulations
- Consider ethical implications of surveillance

### Limitations
- Detection accuracy depends on lighting and camera quality
- May produce false positives in crowded areas
- Requires good network connection for IP cameras
- Performance varies with hardware specifications

## 🛡️ Security & Privacy

- All processing is done locally (no cloud dependency)
- Logs contain no personal identifying information
- Video feeds are not stored permanently
- Configurable data retention policies

## 🤝 Support & Troubleshooting

### Common Issues
1. **Camera not detected**: Check camera permissions and drivers
2. **Low FPS**: Reduce video resolution or use faster model
3. **False alerts**: Adjust detection thresholds
4. **Model loading errors**: Ensure internet connection for initial download

### Getting Help
- Check log files for detailed error messages
- Verify all dependencies are installed correctly
- Ensure camera permissions are granted
- Test with different camera sources

## 📈 Future Enhancements

- [ ] Custom violence detection model training
- [ ] Multi-camera simultaneous monitoring
- [ ] Cloud-based alert notifications
- [ ] Mobile application companion
- [ ] Advanced analytics dashboard
- [ ] Integration with security systems

## 📄 License

This project is developed for educational and security purposes. Please ensure compliance with local laws and regulations when deploying in production environments.

---

**SafeLens** - Protecting communities through intelligent surveillance technology.

For technical support or feature requests, please refer to the documentation or contact the development team.
