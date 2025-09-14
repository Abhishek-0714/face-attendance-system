import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime
from sklearn.neighbors import KNeighborsClassifier
from win32com.client import Dispatch

def speak(text):
    speaker = Dispatch("SAPI.SpVoice")
    speaker.Speak(text)

# Paths
faces_path = 'F:/face-attendance-complete/face-attendance-system/data/faces.pkl'
names_path = 'F:/face-attendance-complete/face-attendance-system/data/names.pkl'
csv_path = 'F:/face-attendance-complete/face-attendance-system/data/attendance.csv'
bg_path = 'F:/face-attendance-complete/face-attendance-system/background.png'

# Load trained data
with open(faces_path, 'rb') as f:
    FACES = pickle.load(f)
with open(names_path, 'rb') as f:
    LABELS = pickle.load(f)

# Train model
knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(FACES, LABELS)

# Setup
video_cap = cv2.VideoCapture(1)
face_cap = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
marked_today = set()

# Load existing CSV to check already marked users today
today_date = datetime.now().strftime("%Y-%m-%d")
if os.path.exists(csv_path):
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header
        for row in reader:
            if len(row) >= 3 and row[2] == today_date:
                marked_today.add(row[0])

# Load background
imgbackground = cv2.imread(bg_path)

while True:
    ret, frame = video_cap.read()
    if not ret:
        print("Camera not found.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cap.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        roi = gray[y:y+h, x:x+w]
        resized = cv2.resize(roi, (75, 100)).flatten().reshape(1, -1)

        try:
            pred = knn.predict(resized)
            name = pred[0]
        except:
            name = "Unknown"

        # Draw box and name label
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.rectangle(frame, (x, y - 40), (x + w, y), (0, 255, 0), -1)
        cv2.putText(frame, name, (x + 5, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Mark attendance only on pressing 'o' and not already marked today
        if cv2.waitKey(1) & 0xFF == ord('o'):
            if name not in marked_today:
                timestamp = datetime.now().strftime("%H:%M:%S")
                marked_today.add(name)

                # Write to CSV
                file_exists = os.path.isfile(csv_path)
                with open(csv_path, mode='a', newline='') as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(['Name', 'Timestamp', 'Date'])
                    writer.writerow([name, timestamp, today_date])
                    print(f"Marked: {name} at {timestamp} on {today_date}")

                speak(f"{name}, your attendance is marked.")
            else:
                speak("Attendance already marked today.")

    # Show with background
    if imgbackground is not None:
        imgbackground[162:162 + 480, 55:55 + 640] = frame
        cv2.imshow("Face Recognition", imgbackground)
    else:
        cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('a'):
        break

video_cap.release()
cv2.destroyAllWindows()