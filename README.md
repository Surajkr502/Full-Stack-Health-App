# Heart Disease Risk Prediction — CardioCare ML Model

A machine learning model that estimates the probability of heart disease from routine clinical attributes such as age, resting blood pressure, cholesterol, maximum heart rate, and ECG/ST-segment findings. The final model is a tuned Random Forest classifier trained with scikit-learn.

This model is **Part 1** of the CardioCare project. Full app (Frontend + Backend + Chat + Booking) will be added in later commits. Right now, this repo contains only the ML Model.

> **Disclaimer:** This model is intended for **screening**, not diagnosis. Its output is a probability estimate. It never says "You have heart disease." It always says "This is a risk score, please consult a doctor." It should not be used as a substitute for evaluation by a qualified medical professional.

## Project Overview

The notebook `ml_model01.ipynb` covers the full workflow:

1. Loading and exploring the dataset
2. Data cleaning (invalid zero values)
3. Preprocessing with scikit-learn pipelines
4. Comparing four classification models with cross-validation
5. Hyperparameter tuning of the Random Forest model
6. Final evaluation on a held-out test set
7. Saving the trained model with `joblib`

## Dataset

The notebook reads a CSV file named `heart (1).csv`. The file is not included in this repository, so place it in the same directory as the notebook before running it.

The dataset contains 918 records and 12 columns:

| Feature | Description |
|---|---|
| `Age` | Age of the patient (years) |
| `Sex` | Sex (`M` / `F`) |
| `ChestPainType` | Chest pain type (`ATA`, `NAP`, `ASY`, `TA`) |
| `RestingBP` | Resting blood pressure (mm Hg) |
| `Cholesterol` | Serum cholesterol (mg/dl) |
| `FastingBS` | Fasting blood sugar > 120 mg/dl (1 = yes, 0 = no) |
| `RestingECG` | Resting ECG result (`Normal`, `ST`, `LVH`) |
| `MaxHR` | Maximum heart rate achieved |
| `ExerciseAngina` | Exercise-induced angina (`Y` / `N`) |
| `Oldpeak` | ST depression induced by exercise |
| `ST_Slope` | Slope of the peak exercise ST segment (`Up`, `Flat`, `Down`) |
| `HeartDisease` | Target label (1 = heart disease, 0 = no heart disease) |

## Data Preprocessing

- No duplicate rows were found.
- One record with `RestingBP = 0` was removed, since a resting blood pressure of zero is not physiologically possible.
- Zero values in `Cholesterol` (171 rows) were treated as missing values and imputed with the median inside the model pipeline. Imputation happens inside the pipeline so that it is fitted only on training data, which avoids data leakage.
- Numerical features are imputed with the median and standardized with `StandardScaler` for Logistic Regression and SVM. Tree-based models use median imputation without scaling.
- Categorical features are imputed with the most frequent value and one-hot encoded.
- The data was split into 80% training and 20% test sets using stratified sampling (`random_state=42`).

## Model Comparison

Four models were compared using 5-fold stratified cross-validation on the training set:

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Random Forest | 0.858 | 0.861 | 0.891 | 0.875 | 0.927 |
| XGBoost | 0.858 | 0.860 | 0.891 | 0.874 | 0.921 |
| SVM | 0.860 | 0.858 | 0.899 | 0.877 | 0.917 |
| Logistic Regression | 0.842 | 0.853 | 0.869 | 0.859 | 0.916 |

Random Forest had the highest ROC-AUC and was selected for hyperparameter tuning.

## Hyperparameter Tuning

A `GridSearchCV` search was run over the following Random Forest parameters, optimizing ROC-AUC:

- `n_estimators`: 100, 200, 300
- `max_depth`: None, 5, 10, 20
- `min_samples_split`: 2, 5, 10
- `min_samples_leaf`: 1, 2, 4
- `max_features`: sqrt, log2

**Best parameters:** `max_depth=None`, `max_features='sqrt'`, `min_samples_leaf=2`, `min_samples_split=5`, `n_estimators=300`

**Best cross-validated ROC-AUC:** 0.931

## Final Test Results

Evaluated on the held-out test set (184 samples):

| Metric | Score |
|---|---|
| Accuracy | 0.886 |
| Precision | 0.886 |
| Recall | 0.912 |
| F1 Score | 0.899 |
| ROC-AUC | 0.935 |

**Confusion matrix** (rows = actual, columns = predicted):

|  | Predicted 0 | Predicted 1 |
|---|---|---|
| **Actual 0** | 70 | 12 |
| **Actual 1** | 9 | 93 |

## How This Model Will Be Used in CardioCare (Future)

When the full app is built, this model will be used like this:

```
User fills 13 fields → Backend (FastAPI) → heart_model.joblib → Returns ONLY probability + risk_level
```

- Backend will return only `{ risk_probability, risk_level }` — for example `{ 0.71, "High" }`
- Frontend / Chat will never convert this probability into a sentence like "You have heart disease."
- Chat will always say: "This is screening, not diagnosis. Please consult a doctor."

This guardrail is already decided at architecture stage, before building the app.

## Requirements

The notebook was developed with the following environment:

- Python 3.10.2
- scikit-learn 1.7.2

Other libraries used:

- pandas
- numpy
- matplotlib
- seaborn
- xgboost
- joblib

Install them with:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn==1.7.2 xgboost joblib
```

## Usage

1. Place `heart (1).csv` in the project directory.
2. Open and run `ml_model01.ipynb` from top to bottom.
3. The trained model is saved as `heart_model.joblib`.

To load the saved model for prediction:

```python
import joblib

model = joblib.load("heart_model.joblib")

# X_new must be a DataFrame with the same 11 feature columns used in training
probability = model.predict_proba(X_new)[:, 1]
```

## Repo Status

- ✅ **Done:** ML Model — `ml_model01.ipynb` + `heart_model.joblib`
- ⏳ **Next:** Backend (FastAPI) — Prediction API
- ⏳ **Next:** Frontend (Next.js 14) — Predict Form + Result Page
- ⏳ **Next:** AI Chat + Booking + Payment

## Limitations

- The model is trained on a single dataset of 918 records, so its performance may not generalize to other populations or clinical settings.
- Cholesterol values recorded as zero are imputed, which can affect predictions for patients with missing cholesterol data.
- The model is a screening tool. It estimates risk and does not diagnose heart disease.

## Future Work

- Validate the model on external datasets.
- Add probability calibration and report threshold-dependent metrics for different risk levels.
- Expose the model through an API (for example, FastAPI) that returns only the probability and risk level.

## Disclaimer

This project is for educational and screening purposes only. It is not a medical device and must not be used as the sole basis for medical decisions.
