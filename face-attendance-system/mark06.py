import cv2
import pickle
import numpy as np
import os
import sys

# Set fixed data path
DATA_PATH = 'F:/face-attendance-complete/face-attendance-system/data/'

# Get user name from command-line argument
if len(sys.argv) < 2:
    print("Usage: python mark06.py <username>")
    exit()
name = sys.argv[1].strip()
if not name:
    print("Name cannot be empty!")
    exit()

# Load Haar cascade for face detection
face_cap = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
if face_cap.empty():
    print("Error: Haar Cascade XML not loaded.")
    exit()

# Start video capture
video_cap = cv2.VideoCapture(1)  # Changed from 1 to 0
if not video_cap.isOpened():
    print("Error: Webcam not accessible.")
    exit()

faces_data = []
i = 0

print(f"\n[INFO] Capturing face data for '{name}'. Press 'a' to stop early...")

while True:
    ret, video_data = video_cap.read()
    if not ret or video_data is None:
        print("Error: Failed to read frame from camera.")
        break

    gray = cv2.cvtColor(video_data, cv2.COLOR_BGR2GRAY)
    faces = face_cap.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        crop_img = video_data[y:y+h, x:x+w]
        resized_img = cv2.resize(crop_img, (50, 50))

        if len(faces_data) < 100 and i % 10 == 0:
            faces_data.append(resized_img)
        i += 1

        cv2.putText(video_data, f"Samples: {len(faces_data)}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.rectangle(video_data, (x, y), (x+w, y+h), (0, 255, 0), 2)

    cv2.imshow("Register Face", video_data)
    if cv2.waitKey(1) == ord("a") or len(faces_data) >= 100:
        break

video_cap.release()
cv2.destroyAllWindows()

if len(faces_data) == 0:
    print("No faces captured. Exiting.")
    exit()

# Convert and reshape
faces_data = np.asarray(faces_data)
faces_data = faces_data.reshape(len(faces_data), -1)

# Save name data
names_file = os.path.join(DATA_PATH, 'names.pkl')
if not os.path.exists(names_file):
    names = [name] * len(faces_data)
    with open(names_file, 'wb') as f:
        pickle.dump(names, f)
else:
    with open(names_file, 'rb') as f:
        names = pickle.load(f)
    names.extend([name] * len(faces_data))
    with open(names_file, 'wb') as f:
        pickle.dump(names, f)

# Save face data
faces_file = os.path.join(DATA_PATH, 'faces.pkl')
if not os.path.exists(faces_file):
    with open(faces_file, 'wb') as f:
        pickle.dump(faces_data, f)
else:
    with open(faces_file, 'rb') as f:
        faces = pickle.load(f)
    if faces.shape[1] != faces_data.shape[1]:
        print(f"Shape mismatch: existing {faces.shape}, new {faces_data.shape}")
        exit()
    faces = np.append(faces, faces_data, axis=0)
    with open(faces_file, 'wb') as f:
        pickle.dump(faces, f)

print(f"\n[SUCCESS] {len(faces_data)} face samples registered for '{name}'.")