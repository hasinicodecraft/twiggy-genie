# SepsisGuard - Clinical Sepsis Risk Prediction System

## Live Demo
https://sepsis-prediction-7anapp9896vcqsgi78fetnv.streamlit.app/

## Project Overview
SepsisGuard is a machine learning based clinical decision support system that predicts sepsis mortality risk from routine patient vitals and medical history. Early detection of sepsis can save lives by enabling timely medical intervention.

## Team Members
- Hasini Thatipalli (24251a05g2)
- A. Rishitha(24251a05d5)
- Sathwika(24251a05e4)

## Academic Details
- Institution: [Your College Name]
- Department: Computer Science and Engineering
- Academic Year: 2024-2028
- Subject: Mini Project

## Problem Statement
Sepsis is one of the leading causes of death in ICUs worldwide. Manual assessment of multiple clinical parameters is time consuming and subjective. This system provides an objective data driven risk score in milliseconds to assist clinical decision making.

## Dataset
- Type: Synthetically generated clinical dataset
- Records: 10,000 patient records
- Features: 11 clinical parameters
- Target: Sepsis positive (1) or Sepsis negative (0)
- Distribution: 73% non-sepsis, 27% sepsis

## Features Used
| Feature | Type | Range |
|---|---|---|
| Age | Numerical | 18-90 years |
| Sex | Categorical | 0=Female, 1=Male |
| BMI | Numerical | 15-45 kg/m2 |
| Systolic BP | Numerical | 70-180 mmHg |
| Diastolic BP | Numerical | 40-110 mmHg |
| Glucose | Numerical | 60-300 mg/dL |
| Cholesterol | Numerical | 120-300 mg/dL |
| Creatinine | Numerical | 0.5-8.0 mg/dL |
| Diabetes | Categorical | 0=No, 1=Yes |
| Hypertension | Categorical | 0=No, 1=Yes |
| Readmission 30d | Categorical | 0=No, 1=Yes |

## Balancing Techniques Used
Since the dataset had class imbalance we used three techniques:
1. SMOTE - creates synthetic minority samples before training
2. Balanced Random Forest - handles imbalance internally during training
3. Threshold Tuning - lowered decision threshold to 0.4 to maximise recall

## ML Techniques Compared
| Technique | Accuracy | Recall | F1 Score |
|---|---|---|---|
| Logistic Regression | 74.25% | 86.43% | 64.36% |
| Decision Tree | 87.70% | 83.64% | 78.53% |
| Random Forest | 88.65% | 84.39% | 80.00% |
| Balanced Random Forest | 88.85% | 84.94% | 80.39% |
| Gradient Boosting (Best) | 89.00% | 85.13% | 80.63% |

## Best Model
Gradient Boosting was selected as the final model because it gave the best accuracy of 89%, recall of 85.13% and F1 score of 80.63%. It builds trees sequentially where each tree corrects the errors of the previous one making it the most powerful model.

## Why Recall is Most Important
In medical applications missing a real sepsis case is far more dangerous than a false alarm. Recall measures how many actual sepsis patients were correctly identified. That is why we prioritised recall over accuracy.

## System Architecture
Patient Data Input
       ↓
Streamlit Web Interface
       ↓
Data Preprocessing (Median Imputation)
       ↓
Gradient Boosting Model
       ↓
Probability Score
       ↓
Threshold Check at 0.4
       ↓
Risk Classification and Visual Output

## Interface Features
- Model comparison table showing all 5 techniques
- Input form for all 11 clinical parameters
- Real time sepsis probability percentage
- HIGH or LOW risk classification with colour coding
- Per feature risk breakdown bars
- Clinical recommendation message

## Tech Stack
- Python 3
- Scikit-learn
- Streamlit
- Google Colab
- GitHub
- Streamlit Cloud

## How to Run
pip install streamlit scikit-learn pandas numpy
streamlit run app.py

## Project Structure
sepsis-prediction/
├── app.py              - Streamlit web application
├── requirements.txt    - Python dependencies
└── README.md           - Project documentation

## Key Learnings
1. Data quality matters more than model complexity
2. Class imbalance is a critical challenge in medical ML
3. Threshold tuning is essential in clinical applications
4. Synthetic data must be generated with domain knowledge to be meaningful

## Limitations
- Synthetic dataset not validated on real patient records
- Only 11 features used
- Not clinically validated by medical professionals

## Future Work
- Use real datasets like MIMIC-III after obtaining proper access
- Add more clinical features like lactate and WBC count
- Add SHAP explainability to show which features influenced each prediction
- Clinical validation by doctors

## Disclaimer
For clinical decision support only. Not a substitute for professional medical judgment.
