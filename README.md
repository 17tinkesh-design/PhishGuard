# PhishGuard – AI-Based Malicious URL Detection

## Overview

PhishGuard is a Machine Learning-based cybersecurity
application that analyzes URLs and identifies potentially
malicious or phishing-related patterns.

It uses URL feature extraction and classification
algorithms to assess URL risk.

## Features

- URL feature extraction
- Phishing URL classification
- Random Forest Machine Learning model
- URL risk score calculation
- Suspicious indicator explanations
- Flask web application
- SQLite scan history
- Dashboard statistics
- Search and risk-level filtering
- Confusion matrix and feature importance analysis

## Technologies Used

- Python
- Pandas
- NumPy
- Scikit-learn
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Matplotlib
- Seaborn

## Machine Learning Algorithms

1. Logistic Regression
2. Decision Tree
3. Random Forest

Random Forest was selected based on the initial
held-out test-set F1-score.

## Model Performance

Initial test results:

| Metric | Result |
|---|---:|
| Accuracy | 99.57% |
| Precision | 99.85% |
| Recall | 99.13% |
| F1-score | 99.49% |
| ROC-AUC | 99.70% |

Note: These are results from a random train-test split.
They do not establish equivalent performance on
previously unseen domains or future phishing campaigns.

## Installation

1. Clone the repository.

2. Create a virtual environment:

   python -m venv venv

3. Activate the environment.

4. Install dependencies:

   pip install -r requirements.txt

5. Train the model:

   python train_model.py

6. Run the application:

   python app.py

7. Open:

   http://127.0.0.1:5000

## Project Structure

PhishGuard/
├── dataset/
├── models/
├── evaluation/
├── database/
├── templates/
├── static/
├── tests/
├── app.py
├── feature_extraction.py
├── train_model.py
├── evaluate_model.py
└── requirements.txt

## Disclaimer

PhishGuard is an educational cybersecurity project.
Its predictions are automated assessments and should
not be treated as guarantees of website safety.