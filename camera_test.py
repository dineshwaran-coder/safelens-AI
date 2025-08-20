"""
Camera Test Script for SafeLens

This script helps diagnose camera connection issues by attempting to connect to
available cameras on the system.
"""

import cv2

def test_camera_connection():
    """Tests all available camera indices from 0 to 9."""
    print("--- Starting Camera Test ---")
    print("Attempting to connect to cameras from index 0 to 9...")
    
    found_camera = False
    
    for i in range(10):
        print(f"\nTesting camera index: {i}")
        cap = cv2.VideoCapture(i)
        
        if cap is None or not cap.isOpened():
            print(f"-> Camera {i}: Not found or unable to open.")
            cap.release()
            continue
        
        print(f"-> Camera {i}: Successfully opened!")
        print("   - Checking frame capture...")
        
        ret, frame = cap.read()
        
        if ret and frame is not None:
            print(f"   - Frame captured successfully (Resolution: {frame.shape[1]}x{frame.shape[0]})")
            print(f"*** SUCCESS: Camera found at index {i}. Use this index in SafeLens. ***")
            found_camera = True
            # Display the camera feed for 3 seconds
            start_time = cv2.getTickCount()
            while (cv2.getTickCount() - start_time) / cv2.getTickFrequency() < 3:
                ret, frame = cap.read()
                if not ret:
                    break
                cv2.imshow(f'Camera Test (Index {i}) - Close this window', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            cv2.destroyAllWindows()
        else:
            print("   - Failed to capture frame from this camera.")
        
        cap.release()
        print("   - Camera released.")

    print("\n--- Camera Test Finished ---")
    if not found_camera:
        print("\n[!] No working camera was found.")
        print("Suggestions:")
        print("1. Ensure your camera is not being used by another application (e.g., Zoom, Skype).")
        print("2. Check if your camera drivers are installed and up to date.")
        print("3. Verify that your operating system's privacy settings allow applications to access the camera.")
        print("4. Make sure the camera is physically connected and turned on.")

if __name__ == "__main__":
    test_camera_connection()
