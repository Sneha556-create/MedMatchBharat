import json
import random
import os
from flask import Flask, jsonify, render_template, request
from scoring_engine import HospitalScoringEngine

app = Flask(__name__, static_folder="static", template_folder="templates")
engine = HospitalScoringEngine()

CHENNAI_LANDMARKS = [
    {"name": "T. Nagar (Pondy Bazaar)", "lat": 13.0418, "lng": 80.2341, "zone": "Central South"},
    {"name": "Chennai Central Railway Station", "lat": 13.0827, "lng": 80.2755, "zone": "North Central"},
    {"name": "Anna Nagar (Tower Park)", "lat": 13.0878, "lng": 80.2144, "zone": "North West"},
    {"name": "Guindy (Kathipara Junction)", "lat": 13.0067, "lng": 80.2025, "zone": "South West"},
    {"name": "Velachery (Phoenix Marketcity)", "lat": 12.9915, "lng": 80.2170, "zone": "South"},
    {"name": "Adyar (Malarmalai Junction)", "lat": 13.0033, "lng": 80.2550, "zone": "South East"},
    {"name": "Marina Beach (Gandhi Statue)", "lat": 13.0475, "lng": 80.2824, "zone": "East Coast"},
    {"name": "Porur (Junction / DLF)", "lat": 13.0339, "lng": 80.1585, "zone": "West"},
    {"name": "OMR Sholinganallur (IT Corridor)", "lat": 12.9010, "lng": 80.2279, "zone": "South IT Expressway"},
    {"name": "Tambaram (Railway Terminal)", "lat": 12.9249, "lng": 80.1000, "zone": "Far South"},
    {"name": "Chennai International Airport (Meenambakkam)", "lat": 12.9941, "lng": 80.1709, "zone": "South Hub"},
    {"name": "Mylapore (Kapaleeshwarar Temple)", "lat": 13.0334, "lng": 80.2694, "zone": "Central Coastal"}
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/landmarks", methods=["GET"])
def get_landmarks():
    return jsonify(CHENNAI_LANDMARKS)

@app.route("/api/hospitals", methods=["GET"])
def get_hospitals():
    return jsonify(engine.hospitals)

@app.route("/api/model_metrics", methods=["GET"])
def get_model_metrics():
    return jsonify(engine.metrics)

@app.route("/api/sample_demo", methods=["GET"])
def get_sample_demo():
    return jsonify(engine.get_sample_data())

@app.route("/api/score", methods=["POST"])
def score_hospitals():
    data = request.get_json() or {}
    lat = float(data.get("lat", 13.0418))
    lng = float(data.get("lng", 80.2341))
    patient_type = data.get("patient_type", "critical")
    algorithm = data.get("algorithm", "xgboost")
    traffic = data.get("traffic", "normal")
    
    result = engine.evaluate_hospitals(
        user_lat=lat,
        user_lng=lng,
        patient_type=patient_type,
        algorithm=algorithm,
        traffic_multiplier=traffic
    )
    return jsonify(result)

@app.route("/api/simulate_spike", methods=["POST"])
def simulate_spike():
    """
    Simulate real-time changes in Chennai hospitals (traffic surge, ICU influx)
    to demonstrate live dynamic re-ranking.
    """
    for h in engine.hospitals:
        # Slight realistic random fluctuation
        delta_beds = random.randint(-4, 4)
        h["available_beds"] = max(2, min(h["total_beds"] - 5, h["available_beds"] + delta_beds))
        
        delta_icu = random.randint(-2, 2)
        h["icu_beds_available"] = max(0, min(h["icu_beds_total"] - 1, h["icu_beds_available"] + delta_icu))
        
        if h["icu_beds_available"] <= 3:
            h["icu_availability"] = "Low"
        elif h["icu_beds_available"] <= 9:
            h["icu_availability"] = "Medium"
        else:
            h["icu_availability"] = "High"

        delta_wait = random.randint(-5, 8)
        h["waiting_time_mins"] = max(5, min(120, h["waiting_time_mins"] + delta_wait))
        h["occupancy_rate"] = round(100.0 - (h["available_beds"] / h["total_beds"] * 100.0), 1)

    return jsonify({"status": "success", "message": "Simulated live telemetry shift across Chennai hospitals."})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
