import cv2
import time
import urllib.request
import json

# Uses OpenCV's built-in upper-body / face Haar cascade (fast & works great at close range)
detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

cap = cv2.VideoCapture(0)  # 0 = default USB or built-in webcam
last_logged = 0
COOLDOWN_SECONDS = 8  # Avoids double-counting the same person standing still

print("Starting anonymous Edge-AI foot-traffic counter...")
print("Zero images or video frames are saved to disk. Press Ctrl+C in terminal to stop.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("No webcam found! Plug in a USB webcam or enable your camera and try again.")
        break

    # Convert to grayscale in RAM for fast, low-CPU edge processing
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    detections = detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))

    now = time.time()
    if len(detections) > 0 and (now - last_logged) > COOLDOWN_SECONDS:
        last_logged = now
        print(f"[Impression Logged] {len(detections)} viewer(s) detected at {time.strftime('%H:%M:%S')}")
        try:
            req = urllib.request.Request(
                "http://localhost:5000/track",
                data=json.dumps({
                    "event_type": "camera_impression",
                    "item_name": "Viewer Attention Detected"
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            urllib.request.urlopen(req, timeout=2)
        except Exception as e:
            print("Waiting for app.py server to start:", e)

    time.sleep(0.25)  # Checks 4 times per second to keep CPU usage ultra-low

cap.release()