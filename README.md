# ML-Based Hospital Evaluation and Navigation
## Smart Hospital Scoring & Recommendation System: *"Nearest is not always best"*

A full-stack, machine learning-driven web application built for **Chennai City** with real-time multi-factor clinical scoring and road traffic congestion evaluation.

---

### Project Credits & Authors
- **RA2411027010067** – Riyansh Lunia
- **RA2411027010068** – Snehapriya Roy
- **RA2411027010069** – Zahra Jeelani

---

## 🎯 The Core Problem Solved
Standard navigation applications (e.g. Google Maps) route ambulances and emergency patients strictly to the **nearest** hospital by physical distance. However:
1. **Limited Beds**: The closest hospital may be operating at 95%+ occupancy.
2. **Missing Resources**: Specialized trauma teams, ventilators, or available ICU beds may be completely full.
3. **Emergency Queue**: Crowded emergency departments introduce 45–60 minute delays before triage.
4. **Traffic Congestion**: Nearby routes through congested city corridors (e.g., Mount Road / Anna Salai / GST Road) can take significantly longer than an alternative hospital with clear arterial access.

**Our Solution**: A unified **Suitability Score (0–100)** powered by **Random Forest** and **XGBoost** algorithms that balances clinical readiness, available resources, route traffic congestion, and emergency wait queues.

---

## 🚦 Traffic Integration & Conditions
The system integrates live arterial corridor traffic modeling across Chennai:
- **Corridors Monitored**: Anna Salai (Mount Road), Poonamallee High Road, Inner Ring Road (100 Feet Road), Mount-Poonamallee Trunk Road, Kamarajar Salai, GST Road, and OMR IT Expressway.
- **Traffic Levels (1 to 5)**:
  - **Level 1**: Free-Flow / Midnight (~36 km/h, 0m delay)
  - **Level 2**: Moderate Traffic (~28 km/h, minor delay)
  - **Level 3**: Normal Daytime Flow (~22 km/h, +3 to +6m delay)
  - **Level 4**: Heavy Peak Congestion (~15 km/h, +8 to +16m delay)
  - **Level 5**: Severe Gridlock / Monsoon Waterlogging (~10 km/h, +14 to +25m delay)
- **Delay Evaluation**: Calculates free-flow transit vs actual traffic delay and applies direct penalties to emergency scoring.

---

## 🔬 Machine Learning Architecture

### Features Evaluated
- **Benefit Factors (+)**: Available Beds %, ICU Availability %, Specialized Equipment & Resource Index, Doctor on Duty Density, Emergency Readiness Score.
- **Cost Penalties (-)**: Emergency Waiting Time (mins), Hospital Occupancy Rate %, Road Distance (km), Live Traffic Congestion Level (1–5).
- **Patient Severity Profiles**:
  - **Critical Emergency**: Prioritizes ICU beds, trauma readiness, and minimal waiting queue. Lack of ICU beds imposes severe non-linear penalties.
  - **General OPD**: Prioritizes available general ward beds, doctor count, and physical proximity.

### Algorithms Compared
1. **Random Forest Regressor (Bagging Ensemble)**:
   - Evaluates random feature subsets across multiple deep decision trees.
   - Robust against noisy telemetry and sensor outliers.
   - **Performance**: $R^2 = 0.9064$, $\text{MAE} = 3.821$, $\text{RMSE} = 4.832$.
2. **XGBoost Regressor (Gradient Boosting)**:
   - Builds sequential boosting trees, correcting residual errors iteratively.
   - Accurately discriminates between closely matched multi-specialty hospitals.
   - **Performance**: $R^2 = 0.9681$, $\text{MAE} = 2.210$, $\text{RMSE} = 2.819$.
3. **Random Boost (Ensemble Blended Mode)**:
   - Combines Random Forest stability with XGBoost gradient boosting precision.
4. **Analytical Multi-Factor Formula**:
   - Baseline: $\text{Score} = \text{Beds} + \text{Resources} + \text{Doctors} + \text{Emergency Readiness} - \text{Wait Time} - \text{Traffic Delay} - \text{Distance Penalty}$.

---

## 🏥 Covered Chennai Hospitals (15 Premier Facilities)
1. **Apollo Hospitals**, Greams Road (Thousand Lights)
2. **Rajiv Gandhi Government General Hospital (RGGGH)**, Park Town / Central
3. **MIOT International**, Manapakkam
4. **Fortis Malar Hospital**, Adyar
5. **Gleneagles HealthCity**, Perumbakkam / OMR
6. **Sri Ramachandra Medical Centre**, Porur
7. **SIMS Hospital**, Vadapalani
8. **MGM Healthcare**, Aminjikarai / Nelson Manickam Road
9. **Kauvery Hospital**, Alwarpet
10. **Prashanth Super Speciality Hospital**, Velachery
11. **Billroth Hospitals**, Shenoy Nagar
12. **Vijaya Hospital**, Vadapalani
13. **Govt Kilpauk Medical College Hospital**, Kilpauk
14. **Dr. Rela Institute & Medical Centre**, Chromepet
15. **Chettinad Super Speciality Hospital**, Kelambakkam / OMR

---

## 💻 Web Application Features

1. **Interactive Chennai Map**:
   - Leaflet.js with live OpenStreetMap tiles.
   - Draggable ambulance/patient marker (or click anywhere in Chennai).
   - Color-coded hospital pins (Green = #1 Recommended, Amber = Nearest, Blue = Hospital).
   - Traffic-aware navigation route line (dynamically colored by traffic congestion level: Emerald for normal/low, Orange for peak, Red for monsoon gridlock).
2. **"Nearest is Not Always Best" Contrast Card**:
   - Side-by-side comparison between the physically nearest hospital vs the ML-recommended facility.
   - Highlights corridor traffic congestion delay (+mins) and emergency wait queues.
   - Automated clinical decision justification explaining why traveling an extra few kilometers saves lifesaving minutes.
3. **Sample Data Demo**:
   - Dedicated tab demonstrating the multi-factor hospital suitability benchmark.
4. **Model Insights & Feature Importance**:
   - Live Chart.js interactive bar chart comparing Random Forest vs XGBoost feature weights.
5. **Live Telemetry Shift Simulator**:
   - "Simulate Live Surge" button that updates bed availability, queues, and occupancy in real-time, instantly recalculating and re-ranking hospitals.

---

## 🚀 How to Run the Project

1. Run the web server:
   ```bash
   python run.py
   ```
   *(Or `python app.py`)*

2. Open your web browser at:
   ```
   http://127.0.0.1:5000
   ```
