# Instructions for Using the `RandomForestClassifier` Model

Below is the documentation needed to access the model built within the <a href='https://colab.research.google.com/drive/1Vf_3jPNSoViuzm8eCWFWoiaxB72j3vzH?usp=sharing'>Google CoLab Notebook</a>. The notebook and the report both document the process taken to reach this model.

The has been package into a pickle and is within the `pickles/` directory and is titled: **student_stress_rf_model**.

## Code Needed to Access the Model
This code will allow you full access to the code. 

```python
# Load the model and expected features on startup
with open("student_stress_rf_model.pkl", "rb") as file:
    payload = pickle.load(file)
    model = payload["model"]
    features = payload["features"]
```

## Test & Confirmation of the Model Properly Working

Below is a verified test case, to ensure you have received the correct model. 

### Test Code


You may need to update the location of where the pickle is. A full program is all include in the same location as the pickle and is referenced as `pickle_test.py`.



```python
import pickle
import pandas as pd

# 1. Load the packaged model data
model_filename = "student_stress_rf_model.pkl"
with open(model_filename, "rb") as file:
    loaded_data = pickle.load(file)
    loaded_model = loaded_data["model"]
    expected_features = loaded_data["features"]

# 2. Hard-coded random student test case from active dataset
test_student_data = {
    'academic_pressure_score': 6.0,
    'anxiety_score': 8.0,
    'attendance_rate': 76.8,
    'burnout_score': 7.6,
    'depression_score': 7.2,
    'missed_submissions_count': 2,
    'sleep_hours_per_day': 6.0,
    'social_support_score': 6.0,
    'study_hours_per_week': 26.0,
    'study_load': 14.0
}

# 3. Align values with expected model feature order
input_vector = [test_student_data[feat] for feat in expected_features]

# 4. Convert to DataFrame to match training configuration header
input_df = pd.DataFrame([input_vector], columns=expected_features)

# 5. Predict class and probability scores
prediction = loaded_model.predict(input_df)[0]
probabilities = loaded_model.predict_proba(input_df)[0]

# Human-readable stress scale mapping
labels = {0: 'Low Stress', 1: 'Moderate Stress', 2: 'High Stress'}

print("--- Standalone Test Case Prediction ---")
print(f"Predicted Stress Class: {prediction} ({labels.get(prediction)})")
print(f"Class Probabilities: {{ 'Low Stress': {probabilities[0]:.4f}, 'Moderate Stress': {probabilities[1]:.4f}, 'High Stress': {probabilities[2]:.4f} }}")
```


### Verified Expected Output
```
--- Standalone Test Case Prediction ---
Predicted Stress Class: 2 (High Stress)
Class Probabilities: { 'Low Stress': 0.0000, 'Moderate Stress': 0.0000, 'High Stress': 1.0000 }
```