# 🏥 Smart Hospital Scoring & Recommendation System | MedMatch Bharat

### ML-Based Hospital Evaluation, Ranking and Navigation

**Nearest is not always best. The right care, sooner.**

---

## 📌 Project Overview

MedMatch Bharat is a Smart Hospital Scoring and Recommendation System designed to help patients and emergency services identify the most suitable hospital based on medical requirements, hospital availability, medical resources, accessibility and traffic conditions.

Traditional hospital-finding applications primarily focus on geographical distance. However, the closest hospital may not necessarily have available beds, ICU facilities, ventilators, specialist doctors or the resources required to treat a particular medical condition.

Our system addresses this limitation by evaluating multiple hospital parameters and generating a suitability score for each hospital.

The project explores two machine learning regression algorithms:

- **Random Forest Regressor**
- **XGBoost Regressor**

It also implements a weighted scoring algorithm as an analytical baseline.

The system ranks hospitals based on their predicted suitability scores and provides information about their availability, distance and estimated travel time.

> **Core idea:** Recommend hospitals based on overall medical suitability and accessibility rather than distance alone.

---

## 🎯 Project Objectives

The primary objectives of this project are:

- Evaluate hospitals using multiple medical and accessibility parameters.
- Consider available beds, ICU capacity, doctors and medical equipment.
- Account for traffic congestion, distance and estimated travel time.
- Develop a patient-specific hospital suitability scoring mechanism.
- Explore machine learning models for predicting hospital suitability.
- Compare Random Forest and XGBoost performance.
- Rank hospitals and recommend the highest-scoring option.
- Demonstrate dynamic hospital re-ranking when availability conditions change.

---

## ❗ Problem Statement

Choosing a hospital based only on geographical distance can lead to unsuitable recommendations.

Some of the major challenges include:

1. **Limited bed availability:** A nearby hospital may already be operating at full capacity.
2. **Unavailable medical resources:** ICU beds, ventilators, operating theatres or diagnostic facilities may not be available.
3. **Specialist availability:** The required medical specialist may not be present.
4. **Long waiting times:** Overcrowded hospitals can delay treatment.
5. **Traffic congestion:** A nearby hospital may take longer to reach because of traffic.
6. **Scattered information:** Hospital capacity, medical resources and navigation information are often considered separately.

### Proposed Solution

A unified hospital evaluation framework that considers medical suitability, availability and accessibility to recommend a more appropriate hospital.

---

## ✨ Key Features

- Multi-parameter hospital evaluation.
- Patient-specific suitability scoring.
- Random Forest-based suitability prediction.
- XGBoost-based suitability prediction.
- Ensemble prediction using both models.
- Weighted scoring baseline.
- Hospital ranking and recommendation.
- Distance calculation using geographical coordinates.
- Traffic-adjusted estimated travel time.
- Chennai hospital demonstration dataset.
- Dynamic hospital availability simulation.
- Model performance metrics and feature importance.
- Interactive Flask-based demonstration interface.

---

## 🧠 Technologies Used

| Category | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| UI Framework | Tailwind CSS, shadcn/ui |
| Icons | Lucide React |
| Routing | TanStack Router |
| Backend | Python, Flask |
| Machine Learning | Scikit-learn, XGBoost |
| Data Processing | Pandas, NumPy |
| Model Persistence | Joblib |
| Dataset | CSV, JSON |
| Development Tools | VS Code, Git, GitHub, Lovable |

---

## 🏗️ System Architecture

The project consists of a React-based frontend prototype and a separate Python-based ML application.

### Overall workflow

```text
              PATIENT / AMBULANCE
                       |
                       v
             Patient Requirements
              Location and Illness
                       |
                       v
               HOSPITAL DATA
        Beds, ICU, Doctors, Resources
                       |
                       v
              DATA PREPROCESSING
         Cleaning, Encoding, Scaling
                       |
                       v
             FEATURE ENGINEERING
       Availability, Occupancy, Traffic
                       |
                       v
             HOSPITAL EVALUATION
                       |
          +------------+------------+
          |            |            |
          v            v            v
      Random       XGBoost      Weighted
      Forest        Model       Scoring
          |            |            |
          +------------+------------+
                       |
                       v
              SUITABILITY SCORE
                       |
                       v
               HOSPITAL RANKING
                       |
                       v
             RECOMMENDED HOSPITAL
                       |
                       v
             DISTANCE AND ETA
                       |
                       v
                 FINAL OUTPUT
```

---

## 📊 Parameters Considered

The system evaluates hospitals using the following parameters:

| Parameter | Description |
|---|---|
| Bed Availability | Percentage of currently available beds |
| ICU Availability | Availability of intensive care beds |
| Resource Score | Availability of medical equipment and facilities |
| Doctor Availability | Availability of doctors and specialists |
| Emergency Readiness | Ability to handle emergency cases |
| Waiting Time | Expected waiting time in minutes |
| Occupancy Rate | Percentage of hospital capacity currently occupied |
| Traffic Congestion | Traffic intensity along the route |
| Distance | Distance between the patient and hospital |
| Patient Type | Critical or general patient requirement |

### Feature Engineering

Raw hospital information is converted into numerical features suitable for machine learning.

Examples:

**Bed Availability Percentage**

```text
(Available Beds / Total Beds) × 100
```

**ICU Availability Percentage**

```text
(Available ICU Beds / Total ICU Beds) × 100
```

**Doctor Availability Index**

```text
(Available Doctors / Reference Doctor Count) × 100
```

The resulting features are used as model inputs.

---

## 🤖 Machine Learning Algorithms

### 1. Random Forest Regressor

Random Forest is an ensemble learning algorithm that combines multiple decision trees to generate predictions.

In our project:

1. Hospital features are supplied as input.
2. Multiple decision trees are trained using different samples of the training data.
3. Each tree predicts a hospital suitability score.
4. The predictions are averaged to generate the final score.

**Why Random Forest?**

- Handles multiple input features.
- Captures nonlinear relationships.
- Provides feature importance.
- Is relatively robust to noisy data.
- Works well for regression problems.

### 2. XGBoost Regressor

XGBoost (Extreme Gradient Boosting) is an ensemble learning algorithm based on gradient-boosted decision trees.

Unlike Random Forest, which builds trees independently, XGBoost builds trees sequentially.

Each new tree attempts to correct errors made by the previous trees.

**Why XGBoost?**

- Captures complex relationships between features.
- Uses gradient boosting for iterative error reduction.
- Supports regularization.
- Often performs well on structured tabular datasets.
- Provides feature importance.

### 3. Ensemble Prediction

The system also supports combining the predictions of Random Forest and XGBoost.

```python
ensemble_prediction = (rf_prediction + xgb_prediction) / 2
```

This produces an average prediction from both models.

### 4. Weighted Scoring Baseline

In addition to machine learning, the project implements a predefined weighted scoring approach.

The score combines positive factors and negative factors.

Positive factors include:
- Available beds
- ICU availability
- Medical resources
- Doctor availability
- Emergency readiness

Negative factors include:
- Waiting time
- Traffic congestion
- Distance
- Hospital occupancy

The weights change according to the patient's requirements.

For critical patients, ICU availability and emergency readiness receive greater importance.

For general patients, bed availability, waiting time and distance receive greater importance.

---

## 📈 Model Evaluation

The models are evaluated using three regression metrics:

| Metric | Meaning |
|---|---|
| R² Score | Measures how well the model explains variation in the target |
| MAE | Mean Absolute Error |
| RMSE | Root Mean Squared Error |

### Current Model Results

The following values are recorded in `ml/models/metrics.json`.

| Metric | Random Forest | XGBoost |
|---|---:|---:|
| R² Score | 0.9064 | 0.9681 |
| MAE | 3.821 | 2.210 |
| RMSE | 4.832 | 2.819 |

**Interpretation:**

- Random Forest achieved an R² score of 0.9064.
- XGBoost achieved an R² score of 0.9681.
- XGBoost recorded lower MAE and RMSE values on the generated test dataset.

Therefore, XGBoost performed better on this particular synthetic-data evaluation.

**Important dataset limitation:** These metrics are obtained using synthetically generated training data. The target suitability scores are mathematically generated from predefined scoring rules with added random variation. They do not establish real-world hospital recommendation accuracy or clinical effectiveness.

---

## 🗂️ Project Structure

### React Frontend

```text
medmatch-bharat-main/
│
├── public/
│
├── src/
│   ├── components/
│   │   └── ui/
│   │
│   ├── hooks/
│   │
│   ├── lib/
│   │   ├── hospital-scoring.ts
│   │   ├── error-capture.ts
│   │   └── utils.ts
│   │
│   ├── routes/
│   │   └── index.tsx
│   │
│   ├── router.tsx
│   ├── styles.css
│   └── start.ts
│
├── package.json
├── vite.config.ts
└── README.md
```

### Python ML Application

```text
ml/
│
├── app.py
│
├── run.py
│
├── scoring_engine.py
│
├── data/
│   ├── chennai_hospitals.json
│   └── training_dataset.csv
│
├── ml/
│   └── train_models.py
│
├── models/
│   ├── random_forest_model.pkl
│   ├── xgboost_model.pkl
│   └── metrics.json
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
└── templates/
    └── index.html
```

### Important Files

| File | Purpose |
|---|---|
| `hospital-scoring.ts` | React frontend weighted scoring algorithm |
| `index.tsx` | Main hospital recommendation interface |
| `train_models.py` | Generates training data and trains both ML models |
| `scoring_engine.py` | Loads models, calculates hospital features and ranks hospitals |
| `app.py` | Flask application and API endpoints |
| `run.py` | Starts the ML demonstration application |
| `chennai_hospitals.json` | Chennai hospital demonstration dataset |
| `training_dataset.csv` | Generated synthetic training dataset |
| `metrics.json` | Model evaluation results and feature importance |

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Node.js and npm
- Python 3.10 or later
- VS Code
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Move into the project directory:

```bash
cd medmatch-bharat-main
```

### 2. Run the React Frontend

Install the dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL displayed in your terminal.

Typically:

```text
http://localhost:5173/
```

### 3. Set Up the Python ML Application

Open a second terminal.

Navigate into the ML directory:

```bash
cd ml
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the Python dependencies:

```bash
pip install flask pandas numpy scikit-learn xgboost joblib
```

### 4. Run the ML Application

The project already contains trained model files in the `models` directory.

Start the Flask application:

```bash
python run.py
```

Open:

```text
http://127.0.0.1:5000/
```

The React frontend and Flask ML demonstration can run simultaneously in separate terminals.

### 5. Retrain the Models (Optional)

If you want to generate a new training dataset and train the models again, navigate to the `ml` directory and run:

```bash
python ml/train_models.py
```

This generates a synthetic dataset, trains Random Forest and XGBoost, evaluates both models, and saves the trained models and evaluation metrics.

---

## 🔌 API Endpoints

The Flask application exposes the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Opens the ML demonstration interface |
| `/api/landmarks` | GET | Returns predefined Chennai landmarks |
| `/api/hospitals` | GET | Returns the hospital dataset |
| `/api/model_metrics` | GET | Returns model evaluation metrics |
| `/api/sample_demo` | GET | Returns sample hospital scoring data |
| `/api/score` | POST | Evaluates and ranks hospitals |
| `/api/simulate_spike` | POST | Simulates changes in hospital availability |

### Example: Hospital Scoring Request

```json
{
  "lat": 13.0418,
  "lng": 80.2341,
  "patient_type": "critical",
  "algorithm": "xgboost",
  "traffic": "normal"
}
```

### Supported Algorithms

```text
xgboost
random_forest
random_boost
weighted
```

Where:

- `xgboost`: Uses the XGBoost prediction.
- `random_forest`: Uses the Random Forest prediction.
- `random_boost`: Uses the average of both predictions.
- `weighted`: Uses the predefined analytical scoring algorithm.

### Traffic Options

```text
low
normal
peak
rain
```

---

## 🏥 Hospital Dataset

The ML demonstration includes a Chennai hospital dataset stored in:

```text
ml/data/chennai_hospitals.json
```

It contains demonstration records for hospitals such as:

- Apollo Hospitals, Greams Road
- Rajiv Gandhi Government General Hospital
- MIOT International
- Fortis Malar Hospital
- Gleneagles HealthCity
- Sri Ramachandra Medical Centre
- SIMS Hospital
- MGM Healthcare
- Kauvery Hospital
- Dr. Rela Institute & Medical Centre

The dataset includes hospital coordinates, bed availability, ICU capacity, ventilators, doctors, specialists, waiting times, occupancy and emergency readiness.

**Dataset disclaimer:** These records are demonstration data and should not be treated as verified live hospital availability, medical staffing or emergency readiness. Actual deployment requires verified data and regular updates from hospitals.

---

## 🧭 Distance and Traffic Calculation

The system calculates geographical distance using the Haversine formula.

The formula estimates the great-circle distance between two latitude-longitude coordinates.

The estimated travel time is then calculated using predefined traffic-dependent average speeds.

The demonstration uses five traffic levels:

| Traffic Level | Assumed Speed |
|---|---:|
| Light | 35 km/h |
| Moderate | 28 km/h |
| Medium | 22 km/h |
| Heavy | 16 km/h |
| Gridlock / Monsoon | 11 km/h |

A baseline allowance is added for ambulance dispatch and initial manoeuvring.

These are illustrative assumptions, not live traffic measurements or guaranteed ETAs.

---

## 🔄 System Workflow

1. The user provides their location and patient requirements.
2. Nearby hospitals are identified.
3. Hospital availability and medical resource information are retrieved.
4. Navigation-related features are calculated.
5. Data is transformed into machine learning input features.
6. Random Forest, XGBoost or weighted scoring evaluates each hospital.
7. Hospitals are ranked according to their final suitability scores.
8. The highest-scoring hospital is recommended.
9. Distance and estimated travel time are displayed.

---

## 🚀 Future Enhancements

The project can be extended through the following improvements:

- Integration with verified real-time hospital databases.
- Live bed and ICU availability updates.
- Google Maps or other navigation API integration.
- Real-time traffic information.
- Emergency-specific recommendation models for cardiac cases, strokes, trauma and pediatric emergencies.
- Hospital occupancy prediction using historical data.
- Mobile application for patients and ambulance drivers.
- Integration with hospital management systems.
- City-wide deployment across multiple Indian cities.
- Model retraining using verified historical hospital data.
- Integration of the React frontend with the Flask ML backend.

---

## ⚠️ Limitations and Responsible Use

This project is an academic prototype and decision-support demonstration.

- The training dataset is synthetic.
- The Chennai hospital records are illustrative and are not verified live records.
- Traffic conditions are simulated using predefined speed assumptions.
- The model evaluation metrics do not demonstrate clinical accuracy.
- The current React and Flask applications run separately and require further integration for a unified deployment.
- Recommendations must not replace emergency medical services, hospital confirmation or qualified clinical judgement.

In an actual emergency, users should contact the appropriate emergency services rather than delay care while comparing hospital scores.

---



**Project: Smart Hospital Scoring & Recommendation System**



---

## 🎓 Academic Project

Developed as an academic project exploring machine learning, healthcare technology, data-driven decision support and intelligent hospital recommendation systems.

---

## ⭐ Acknowledgements

We acknowledge the open-source libraries and frameworks used in developing this project, including React, TypeScript, Python, Flask, Scikit-learn, XGBoost, Pandas and NumPy.

---

**MedMatch Bharat — Because the nearest hospital isn't always the right hospital.**
