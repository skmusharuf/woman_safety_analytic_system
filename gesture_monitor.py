import cv2
import mediapipe as mp
import requests
from app.utils.gesture_detection import detect_distress

SOS_API = "http://127.0.0.1:5000/sos/trigger"

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

def trigger_sos():
    try:
        requests.post(SOS_API, json={"lat": 17.385, "lng": 78.4867})
        print("🚨 SOS Triggered")
    except:
        print("Failed to trigger SOS")

cap = cv2.VideoCapture(0)

print("Gesture monitor started...")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    # ✅ Only run detection if landmarks exist
    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark

        if detect_distress(landmarks):
            trigger_sos()
            cv2.putText(frame, "DISTRESS DETECTED", (30,50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)

    cv2.imshow("Gesture Monitor", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()