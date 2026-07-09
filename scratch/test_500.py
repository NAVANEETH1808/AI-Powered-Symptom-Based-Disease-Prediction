import requests
import json

payload = {
    "symptom": "chest pain",
    "severity": "Very Severe",
    "duration": "Few Hours",
    "frequency": "Constant",
    "age": 62,
    "sex": "Male",
    "medicalHistory": ["High Blood Pressure", "Hypertension"],
    "bodyPart": "Chest",
    "subBodyPart": "Center Chest",
    "feeling": "Pain",
    "additionalNotes": "Shortness of breath and profuse sweating. Tightness in chest radiating to left arm."
}

try:
    r = requests.post("http://localhost:5000/predict", json=payload)
    print("Status Code:", r.status_code)
    if r.status_code == 500:
        print("Response Text:")
        print(r.text[:2000]) # Print first 2000 chars of HTML traceback
except Exception as e:
    print("Error:", e)
