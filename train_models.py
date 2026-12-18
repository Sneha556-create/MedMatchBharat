"""
Machine Learning Training Pipeline for Smart Hospital Scoring & Recommendation System
Algorithms: Random Forest Regressor & XGBoost Regressor
Dataset & Features follow the presentation specifications:
- Benefits: Available Beds %, ICU Availability %, Resource Score, Doctor Availability, Emergency Readiness
- Costs: Expected Waiting Time, Distance, Traffic Delay, Occupancy Rate
- Profiles: Critical Emergency vs General Patient
"""

import json
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor

np.random.seed(42)

FEATURE_COLUMNS = [
    "bed_availability_pct",      # 0 to 100
    "icu_availability_pct",      # 0 to 100
    "resource_score",            # 0 to 100 (OT, ventilators, equipment)
    "doctor_availability_idx",   # 0 to 100
    "emergency_readiness",       # 0 to 100
    "waiting_time_mins",         # 5 to 120 mins
    "occupancy_rate",            # 20 to 100%
    "traffic_congestion_level",  # 1 to 5 (1: low, 5: severe gridlock)
    "distance_km",               # 0.5 to 35 km
    "is_critical_patient",       # 1 for Critical/ICU/Trauma, 0 for General OPD
]

def generate_synthetic_training_data(n_samples=3000):
    bed_avail = np.random.uniform(5, 95, n_samples)
    icu_avail = np.random.uniform(0, 95, n_samples)
    resource_score = np.random.uniform(30, 100, n_samples)
    doctor_avail = np.random.uniform(20, 100, n_samples)
    emergency_readiness = np.random.uniform(40, 100, n_samples)
    waiting_time = np.random.exponential(scale=25, size=n_samples) + 5
    waiting_time = np.clip(waiting_time, 5, 120)
    
    occupancy = 100 - bed_avail + np.random.normal(0, 5, n_samples)
    occupancy = np.clip(occupancy, 15, 100)
    
    traffic_level = np.random.randint(1, 6, n_samples) # 1 to 5
    distance = np.random.uniform(0.5, 30.0, n_samples)
    is_critical = np.random.choice([0, 1], size=n_samples, p=[0.45, 0.55])
    
    df = pd.DataFrame({
        "bed_availability_pct": bed_avail,
        "icu_availability_pct": icu_avail,
        "resource_score": resource_score,
        "doctor_availability_idx": doctor_avail,
        "emergency_readiness": emergency_readiness,
        "waiting_time_mins": waiting_time,
        "occupancy_rate": occupancy,
        "traffic_congestion_level": traffic_level,
        "distance_km": distance,
        "is_critical_patient": is_critical
    })

    # Mathematical multi-factor formulation:
    # Benefit parameters: Beds, Resources, Doctors, Emergency Readiness
    # Cost parameters: Waiting time, Traffic delay, Distance penalty
    # Weights adapt dynamically based on patient profile (Critical vs General)
    
    scores = []
    for idx, row in df.iterrows():
        b_bed = row["bed_availability_pct"] / 100.0
        b_icu = row["icu_availability_pct"] / 100.0
        b_res = row["resource_score"] / 100.0
        b_doc = row["doctor_availability_idx"] / 100.0
        b_ready = row["emergency_readiness"] / 100.0
        
        c_wait = min(row["waiting_time_mins"] / 90.0, 1.2)
        c_traffic = (row["traffic_congestion_level"] - 1) / 4.0
        c_dist = min(row["distance_km"] / 25.0, 1.2)
        c_occ = (row["occupancy_rate"] - 20) / 80.0
        
        if row["is_critical_patient"] == 1:
            # Critical Patient: ICU, Emergency Readiness & Resources carry maximum weight
            # High waiting time or lack of ICU is heavily penalized
            benefit = (0.35 * b_icu + 0.25 * b_ready + 0.18 * b_res + 0.12 * b_doc + 0.10 * b_bed)
            cost = (0.40 * c_wait + 0.35 * c_traffic + 0.25 * c_dist + 0.15 * c_occ)
            
            # Non-linear penalty if ICU unavailable for critical case
            if row["icu_availability_pct"] < 5:
                benefit *= 0.50
        else:
            # General Patient: Beds, Waiting Time and Distance matter more
            benefit = (0.35 * b_bed + 0.25 * b_doc + 0.20 * b_res + 0.10 * b_ready + 0.10 * b_icu)
            cost = (0.45 * c_wait + 0.30 * c_dist + 0.25 * c_traffic + 0.10 * c_occ)

        raw_score = (benefit * 100.0) - (cost * 38.0)
        
        # Add slight realistic stochastic variance
        noise = np.random.normal(0, 1.5)
        final_score = np.clip(raw_score + 10.0 + noise, 5.0, 99.0)
        scores.append(round(final_score, 2))
        
    df["suitability_score"] = scores
    return df

def train_and_evaluate():
    print("Generating synthetic training dataset matching PPT formulation...")
    df = generate_synthetic_training_data(4000)
    
    os.makedirs("models", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/training_dataset.csv", index=False)
    print(f"Dataset generated with {len(df)} records. Sample head:\n", df.head(2))

    X = df[FEATURE_COLUMNS]
    y = df["suitability_score"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 1. Random Forest Regressor
    print("\nTraining Random Forest Regressor...")
    rf = RandomForestRegressor(
        n_estimators=180,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    rf.fit(X_train, y_train)
    rf_preds = rf.predict(X_test)
    rf_r2 = r2_score(y_test, rf_preds)
    rf_mae = mean_absolute_error(y_test, rf_preds)
    rf_rmse = np.sqrt(mean_squared_error(y_test, rf_preds))

    # 2. XGBoost Regressor
    print("Training XGBoost Regressor...")
    xgb = XGBRegressor(
        n_estimators=160,
        learning_rate=0.08,
        max_depth=5,
        subsample=0.85,
        colsample_bytree=0.85,
        random_state=42
    )
    xgb.fit(X_train, y_train)
    xgb_preds = xgb.predict(X_test)
    xgb_r2 = r2_score(y_test, xgb_preds)
    xgb_mae = mean_absolute_error(y_test, xgb_preds)
    xgb_rmse = np.sqrt(mean_squared_error(y_test, xgb_preds))

    print(f"\n--- Model Comparison Results ---")
    print(f"Random Forest -> R2: {rf_r2:.4f}, MAE: {rf_mae:.3f}, RMSE: {rf_rmse:.3f}")
    print(f"XGBoost       -> R2: {xgb_r2:.4f}, MAE: {xgb_mae:.3f}, RMSE: {xgb_rmse:.3f}")

    # Feature Importances
    rf_fi = dict(zip(FEATURE_COLUMNS, [round(float(v), 4) for v in rf.feature_importances_]))
    xgb_fi = dict(zip(FEATURE_COLUMNS, [round(float(v), 4) for v in xgb.feature_importances_]))

    metrics = {
        "random_forest": {
            "name": "Random Forest Regressor",
            "r2_score": round(float(rf_r2), 4),
            "mae": round(float(rf_mae), 3),
            "rmse": round(float(rf_rmse), 3),
            "feature_importance": rf_fi
        },
        "xgboost": {
            "name": "XGBoost Regressor",
            "r2_score": round(float(xgb_r2), 4),
            "mae": round(float(xgb_mae), 3),
            "rmse": round(float(xgb_rmse), 3),
            "feature_importance": xgb_fi
        },
        "feature_columns": FEATURE_COLUMNS
    }

    # Save models
    joblib.dump(rf, "models/random_forest_model.pkl")
    joblib.dump(xgb, "models/xgboost_model.pkl")
    
    with open("models/metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print("\nModels and metrics successfully saved to `models/` directory!")

if __name__ == "__main__":
    train_and_evaluate()
