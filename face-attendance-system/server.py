from flask import Flask, render_template, request
import subprocess
import csv
import os
import pickle

app = Flask(__name__)
csv_path = 'F:/face-attendance-complete/face-attendance-system/data/attendance.csv'
names_path = 'F:/face-attendance-complete/face-attendance-system/data/names.pkl'

# Ensure directories
os.makedirs(os.path.dirname(csv_path), exist_ok=True)

# Load registered names
if os.path.exists(names_path):
    with open(names_path, 'rb') as f:
        names_list = pickle.load(f)
else:
    names_list = []

# Create CSV file with header if it doesn't exist
if not os.path.exists(csv_path):
    with open(csv_path, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Name', 'Timestamp', 'Date'])

@app.route('/')
def home():
    return render_template('index.html', message='')

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    try:
        subprocess.run(["python", "F:/face-attendance-complete/face-attendance-system/mark06.py", username], check=True)
        return render_template('index.html', message=f"{username} registered successfully.")
    except Exception as e:
        return render_template('index.html', message=f"Error during registration: {str(e)}")

@app.route('/mark', methods=['POST'])
def mark_attendance():
    try:
        subprocess.run(["python", "F:/face-attendance-complete/face-attendance-system/mark07.py"], check=True)
        return render_template('index.html', message="Attendance marked successfully.")
    except Exception as e:
        return render_template('index.html', message=f"Error during marking: {str(e)}")

@app.route('/records', methods=['GET'])
def view_records():
    data = []
    if os.path.exists(csv_path):
        with open(csv_path, mode='r') as f:
            reader = csv.reader(f)
            next(reader)  # skip header
            data = list(reader)
    return render_template('records.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)