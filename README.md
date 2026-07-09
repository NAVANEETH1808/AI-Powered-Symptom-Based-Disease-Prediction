# AI-Powered Symptom-Based Disease Prediction

A web-based healthcare application that predicts possible diseases from user-reported symptoms and recommends the appropriate medical specialist. The application combines machine learning with rule-based clinical reasoning to provide ranked disease predictions and generate structured clinical reports.

## Features

- Symptom-based disease prediction
- Specialist doctor recommendation
- Multi-step symptom selection workflow
- Clinical reasoning with confidence scoring
- Semantic symptom normalization
- Emergency symptom identification
- Patient report generation
- Responsive web interface
- SQLite database integration
- Modular Flask backend

---

## Tech Stack

### Backend
- Python
- Flask
- SQLite
- Scikit-learn
- Pandas
- NumPy

### Frontend
- HTML
- CSS
- JavaScript
- Bootstrap

### Machine Learning
- Random Forest Classifier
- Clinical Calibration
- Hybrid Prediction Engine

---

## Project Structure

```
.
├── app.py
├── config/
├── data/
├── models/
├── scratch/
├── static/
├── templates/
├── patient_logger.py
└── README.md
```

---

## Workflow

1. Select the affected body part.
2. Choose symptoms through the guided interface.
3. Provide additional health information.
4. Symptoms are normalized and processed.
5. Machine learning predicts likely diseases.
6. Clinical reasoning refines the prediction.
7. Recommended medical specialists are displayed.
8. A structured clinical report is generated.

---

## Installation

Clone the repository.

```bash
git clone https://github.com/NAVANEETH1808/AI-Powered-Symptom-Based-Disease-Prediction.git
```

Move into the project directory.

```bash
cd AI-Powered-Symptom-Based-Disease-Prediction
```

Install the required packages.

```bash
pip install -r requirements.txt
```

Run the application.

```bash
python app.py
```

Open your browser and visit:

```
http://127.0.0.1:5000
```

---

## Machine Learning Pipeline

- Dataset preprocessing
- Symptom normalization
- Feature engineering
- Random Forest training
- Clinical calibration
- Disease ranking
- Specialist recommendation

---

## Current Capabilities

- Predicts multiple possible diseases
- Provides confidence-based ranking
- Suggests relevant medical specialists
- Generates structured patient reports
- Handles semantic variations of symptoms

---

## Future Improvements

- Electronic Health Record (EHR) integration
- Explainable AI (XAI)
- Voice-based symptom input
- Mobile application
- Cloud deployment
- Multi-language support

---

## Disclaimer

This project is intended for educational and research purposes only. It is not a substitute for professional medical diagnosis or treatment.

---

## Author

**N. Navaneeth**

B.Tech – Electronics and Communication Engineering (ECE)

Passionate about Artificial Intelligence, Machine Learning, Healthcare Technology, Embedded Systems, and Full-Stack Development.

GitHub: https://github.com/NAVANEETH1808
