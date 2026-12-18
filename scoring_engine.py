import json
import math
import os
import joblib
import numpy as np
import pandas as pd

CHOOSE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(CHOOSE_DIR, "models")
DATA_DIR = os.path.join(CHOOSE_DIR, "data")

class HospitalScoringEngine:
    def __init__(self):
        self.hospitals = self._load_hospitals()
        self.rf_model = joblib.load(os.path.join(MODELS_DIR, "random_forest_model.pkl"))
        self.xgb_model = joblib.load(os.path.join(MODELS_DIR, "xgboost_model.pkl"))
        with open(os.path.join(MODELS_DIR, "metrics.json"), "r") as f:
            self.metrics = json.load(f)
        self.feature_columns = self.metrics.get("feature_columns", [])

    def _load_hospitals(self):
        path = os.path.join(DATA_DIR, "chennai_hospitals.json")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def haversine_distance(lat1, lon1, lat2, lon2):
        """Calculate great-circle distance in km between two lat/lon points."""
        R = 6371.0  # Earth radius in kilometers
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return round(R * c, 2)

    def calculate_traffic_and_travel_time(self, distance_km, local_traffic_level):
        """
        Calculates travel time in minutes based on Chennai city speeds and corridor traffic.
        Traffic level 1 (Light Traffic): ~36 km/h
        Traffic level 2 (Moderate Traffic): ~28 km/h
        Traffic level 3 (Medium Congestion): ~22 km/h
        Traffic level 4 (Heavy Peak Congestion): ~15 km/h
        Traffic level 5 (Severe Gridlock / Monsoon Flooding): ~10 km/h
        """
        speeds = {1: 36.0, 2: 28.0, 3: 22.0, 4: 15.0, 5: 10.0}
        speed = speeds.get(int(local_traffic_level), 22.0)
        
        # Free-flow ideal transit time without traffic congestion (~45 km/h)
        free_flow_mins = (distance_km / 45.0) * 60.0 + 2.0
        
        # Real-world transit time under current traffic + ambulance dispatch buffer
        actual_travel_mins = (distance_km / speed) * 60.0 + 3.0
        
        # Traffic delay added due to road congestion
        traffic_delay_mins = max(0.0, actual_travel_mins - free_flow_mins)
        
        traffic_labels = {
            1: "Light Traffic",
            2: "Moderate Traffic",
            3: "Medium Congestion",
            4: "Heavy Peak Congestion",
            5: "Severe Gridlock / Rain Waterlogging"
        }
        
        return {
            "travel_time_mins": round(actual_travel_mins, 1),
            "free_flow_mins": round(free_flow_mins, 1),
            "traffic_delay_mins": round(traffic_delay_mins, 1),
            "traffic_label": traffic_labels.get(int(local_traffic_level), "Medium Congestion")
        }

    def _determine_corridor(self, locality):
        loc = locality.lower()
        if "greams" in loc or "thousand lights" in loc:
            return "Anna Salai (Mount Road) Corridor"
        elif "park town" in loc or "central" in loc or "kilpauk" in loc:
            return "Poonamallee High Road / Central Corridor"
        elif "vadapalani" in loc or "aminjikarai" in loc:
            return "Inner Ring Road (100 Feet Road)"
        elif "porur" in loc or "manapakkam" in loc:
            return "Mount-Poonamallee Trunk Road"
        elif "adyar" in loc or "alwarpet" in loc:
            return "Kamarajar Salai / Sardar Patel Road"
        elif "perumbakkam" in loc or "kelambakkam" in loc:
            return "Old Mahabalipuram Road (OMR IT Expressway)"
        elif "chromepet" in loc:
            return "Grand Southern Trunk (GST Road)"
        elif "velachery" in loc:
            return "Velachery Bypass / 100 Feet Road"
        else:
            return "Chennai Metropolitan Arterial Network"

    def evaluate_hospitals(self, user_lat, user_lng, patient_type="critical", 
                           algorithm="xgboost", traffic_multiplier="normal",
                           custom_weights=None):
        """
        Evaluate all hospitals from the given patient location considering traffic conditions.
        algorithm options: 'xgboost', 'random_forest', 'random_boost' (ensemble), 'weighted'
        """
        is_critical = 1 if patient_type == "critical" else 0
        
        # Base traffic multiplier mapping
        traffic_map = {
            "low": 1,
            "normal": 3,
            "peak": 4,
            "rain": 5
        }
        base_traffic = traffic_map.get(traffic_multiplier, 3)

        evaluated_list = []
        feature_rows = []

        for h in self.hospitals:
            # Calculate distance
            dist = self.haversine_distance(user_lat, user_lng, h["lat"], h["lng"])
            corridor = self._determine_corridor(h["locality"])

            # Corridor-specific traffic adjustments:
            # Anna Salai, Central, and GST corridors experience heavier bottlenecks
            local_traffic = base_traffic
            if any(key in h["locality"].lower() for key in ["central", "thousand lights", "vadapalani", "kilpauk"]):
                local_traffic = min(5, base_traffic + 1)
            elif traffic_multiplier == "rain" and any(key in h["locality"].lower() for key in ["velachery", "perumbakkam"]):
                local_traffic = 5  # Severe waterlogging hotspot

            traffic_data = self.calculate_traffic_and_travel_time(dist, local_traffic)

            # Feature extractions
            bed_avail_pct = round((h["available_beds"] / h["total_beds"]) * 100.0, 1)
            icu_avail_pct = round((h["icu_beds_available"] / h["icu_beds_total"]) * 100.0, 1)
            
            res_rating_map = {"Excellent": 95, "Good": 78, "Moderate": 60, "Basic": 40}
            resource_score = res_rating_map.get(h.get("resources_rating", "Good"), 80)
            
            doc_idx = min(100, int((h["doctors_available"] / 50.0) * 100))
            emergency_readiness = h["emergency_readiness"]
            waiting_time = h["waiting_time_mins"]
            occupancy = h["occupancy_rate"]

            row = [
                bed_avail_pct,
                icu_avail_pct,
                resource_score,
                doc_idx,
                emergency_readiness,
                waiting_time,
                occupancy,
                local_traffic,
                dist,
                is_critical
            ]
            feature_rows.append(row)

            evaluated_list.append({
                "hospital": h,
                "distance_km": dist,
                "traffic_level": local_traffic,
                "traffic_label": traffic_data["traffic_label"],
                "travel_time_mins": traffic_data["travel_time_mins"],
                "free_flow_mins": traffic_data["free_flow_mins"],
                "traffic_delay_mins": traffic_data["traffic_delay_mins"],
                "corridor": corridor,
                "bed_avail_pct": bed_avail_pct,
                "icu_avail_pct": icu_avail_pct,
                "resource_score": resource_score,
                "doctor_idx": doc_idx,
                "emergency_readiness": emergency_readiness,
                "waiting_time_mins": waiting_time,
                "occupancy_rate": occupancy,
                "features": row
            })

        X_df = pd.DataFrame(feature_rows, columns=self.feature_columns)

        # Compute predictions
        rf_preds = self.rf_model.predict(X_df)
        xgb_preds = self.xgb_model.predict(X_df)
        ensemble_preds = (rf_preds + xgb_preds) / 2.0

        # Compute analytical multi-factor weighted score
        weighted_scores = []
        for row in evaluated_list:
            b_bed = row["bed_avail_pct"] / 100.0
            b_icu = row["icu_avail_pct"] / 100.0
            b_res = row["resource_score"] / 100.0
            b_doc = row["doctor_idx"] / 100.0
            b_ready = row["emergency_readiness"] / 100.0
            
            # Costs: waiting time, traffic delay penalty, distance, occupancy
            c_wait = min(row["waiting_time_mins"] / 90.0, 1.2)
            c_traffic = (row["traffic_level"] - 1) / 4.0
            c_dist = min(row["distance_km"] / 25.0, 1.2)
            c_occ = (row["occupancy_rate"] - 20) / 80.0

            if is_critical == 1:
                benefit = (0.35 * b_icu + 0.25 * b_ready + 0.18 * b_res + 0.12 * b_doc + 0.10 * b_bed)
                # Traffic congestion and queue delays heavily penalize emergency cases
                cost = (0.40 * c_wait + 0.35 * c_traffic + 0.25 * c_dist + 0.15 * c_occ)
                if row["icu_avail_pct"] < 5:
                    benefit *= 0.50
            else:
                benefit = (0.35 * b_bed + 0.25 * b_doc + 0.20 * b_res + 0.10 * b_ready + 0.10 * b_icu)
                cost = (0.45 * c_wait + 0.30 * c_dist + 0.25 * c_traffic + 0.10 * c_occ)

            raw_score = (benefit * 100.0) - (cost * 38.0) + 10.0
            weighted_scores.append(round(float(np.clip(raw_score, 10.0, 99.0)), 1))

        # Assign scores to evaluated_list
        for i, item in enumerate(evaluated_list):
            item["score_rf"] = round(float(np.clip(rf_preds[i], 0, 100)), 1)
            item["score_xgb"] = round(float(np.clip(xgb_preds[i], 0, 100)), 1)
            item["score_ensemble"] = round(float(np.clip(ensemble_preds[i], 0, 100)), 1)
            item["score_weighted"] = weighted_scores[i]

            # Selected algorithm score
            if algorithm == "random_forest":
                item["final_score"] = item["score_rf"]
            elif algorithm == "xgboost":
                item["final_score"] = item["score_xgb"]
            elif algorithm == "random_boost":
                item["final_score"] = item["score_ensemble"]
            else:
                item["final_score"] = item["score_weighted"]

        # Sort by final_score descending
        ranked_hospitals = sorted(evaluated_list, key=lambda x: x["final_score"], reverse=True)
        for rank_idx, item in enumerate(ranked_hospitals, 1):
            item["rank"] = rank_idx

        # Find Nearest Hospital
        nearest_hospital = min(evaluated_list, key=lambda x: x["distance_km"])
        recommended_hospital = ranked_hospitals[0]

        # Generate comparison
        nearest_is_best = (nearest_hospital["hospital"]["id"] == recommended_hospital["hospital"]["id"])
        
        comparison = {
            "nearest_is_best": nearest_is_best,
            "nearest_hospital": {
                "name": nearest_hospital["hospital"]["name"],
                "distance_km": nearest_hospital["distance_km"],
                "travel_time_mins": nearest_hospital["travel_time_mins"],
                "traffic_delay_mins": nearest_hospital["traffic_delay_mins"],
                "traffic_level": nearest_hospital["traffic_level"],
                "traffic_label": nearest_hospital["traffic_label"],
                "corridor": nearest_hospital["corridor"],
                "score": nearest_hospital["final_score"],
                "bed_avail_pct": nearest_hospital["bed_avail_pct"],
                "icu_avail_pct": nearest_hospital["icu_avail_pct"],
                "icu_beds_available": nearest_hospital["hospital"]["icu_beds_available"],
                "waiting_time_mins": nearest_hospital["waiting_time_mins"],
                "rank": nearest_hospital["rank"]
            },
            "recommended_hospital": {
                "name": recommended_hospital["hospital"]["name"],
                "distance_km": recommended_hospital["distance_km"],
                "travel_time_mins": recommended_hospital["travel_time_mins"],
                "traffic_delay_mins": recommended_hospital["traffic_delay_mins"],
                "traffic_level": recommended_hospital["traffic_level"],
                "traffic_label": recommended_hospital["traffic_label"],
                "corridor": recommended_hospital["corridor"],
                "score": recommended_hospital["final_score"],
                "bed_avail_pct": recommended_hospital["bed_avail_pct"],
                "icu_avail_pct": recommended_hospital["icu_avail_pct"],
                "icu_beds_available": recommended_hospital["hospital"]["icu_beds_available"],
                "waiting_time_mins": recommended_hospital["waiting_time_mins"],
                "rank": recommended_hospital["rank"]
            },
            "explanation": self._generate_explanation(nearest_hospital, recommended_hospital, is_critical)
        }

        return {
            "user_location": {"lat": user_lat, "lng": user_lng},
            "patient_type": patient_type,
            "algorithm_used": algorithm,
            "traffic_condition": traffic_multiplier,
            "ranked_hospitals": ranked_hospitals,
            "recommended_hospital": recommended_hospital,
            "nearest_hospital": nearest_hospital,
            "comparison": comparison,
            "model_metrics": self.metrics
        }

    def _generate_explanation(self, nearest, recommended, is_critical):
        if nearest["hospital"]["id"] == recommended["hospital"]["id"]:
            return (f"The nearest hospital ({recommended['hospital']['name']}) is also the highest-scoring "
                    f"choice with optimal beds, ICU capacity, manageable traffic delay (+{recommended['traffic_delay_mins']} mins), "
                    f"and rapid emergency intake.")
        
        dist_diff = round(recommended["distance_km"] - nearest["distance_km"], 1)
        wait_diff = nearest["waiting_time_mins"] - recommended["waiting_time_mins"]
        traffic_penalty = nearest["traffic_delay_mins"]
        
        reason_parts = []
        if is_critical:
            reason_parts.append(
                f"Although {nearest['hospital']['name']} is {dist_diff} km closer, its route suffers a "
                f"+{traffic_penalty} min traffic congestion delay along {nearest['corridor']} ({nearest['traffic_label']}), "
                f"and it currently has only {nearest['hospital']['icu_beds_available']} ICU beds available with a {nearest['waiting_time_mins']} min queue."
            )
            reason_parts.append(
                f"{recommended['hospital']['name']} offers {recommended['hospital']['icu_beds_available']} available ICU beds, "
                f"{recommended['emergency_readiness']}% emergency readiness, and an expected wait of only {recommended['waiting_time_mins']} mins."
            )
            reason_parts.append(
                f"When combining route transit time and emergency wait queues, routing to {recommended['hospital']['name']} delivers "
                f"faster medical intervention despite the distance."
            )
        else:
            reason_parts.append(
                f"{nearest['hospital']['name']} is geographically closer by {dist_diff} km, but faces high occupancy ({nearest['occupancy_rate']}%), "
                f"a +{traffic_penalty} min road traffic delay along {nearest['corridor']}, and a {nearest['waiting_time_mins']} min OPD wait."
            )
            reason_parts.append(
                f"{recommended['hospital']['name']} has superior bed availability ({recommended['bed_avail_pct']}%) and smoother corridor flow, "
                f"making it the optimal treatment center."
            )
        return " ".join(reason_parts)

    def get_sample_data(self):
        """
        Sample Data Scoring Demo:
        Demonstrates how multi-factor evaluation ranks hospitals based on beds, ICU, traffic, and waiting time.
        """
        return {
            "title": "Sample Hospital Scoring Benchmark",
            "subtitle": "Nearest is not always best",
            "hospitals": [
                {
                    "name": "Hospital A",
                    "bed_availability": "90%",
                    "bed_avail_pct": 90,
                    "icu_availability": "High",
                    "resources": "Excellent",
                    "doctor_availability": "High",
                    "traffic": "High Congestion",
                    "travel_time": "25 min",
                    "waiting_time": "30 min",
                    "overall_score": 78,
                    "status": "High traffic delay & wait time penalty"
                },
                {
                    "name": "Hospital B",
                    "bed_availability": "60%",
                    "bed_avail_pct": 60,
                    "icu_availability": "Medium",
                    "resources": "Good",
                    "doctor_availability": "High",
                    "traffic": "Low Traffic",
                    "travel_time": "18 min",
                    "waiting_time": "15 min",
                    "overall_score": 82,
                    "status": "Nearest (18 min) but lower ICU & bed buffer"
                },
                {
                    "name": "Hospital C",
                    "bed_availability": "80%",
                    "bed_avail_pct": 80,
                    "icu_availability": "High",
                    "resources": "Excellent",
                    "doctor_availability": "Medium",
                    "traffic": "Moderate Traffic",
                    "travel_time": "20 min",
                    "waiting_time": "20 min",
                    "overall_score": 85,
                    "status": "RECOMMENDED (Optimal balance of ICU, beds & transit access)"
                }
            ],
            "recommended": "Hospital C",
            "recommended_score": 85,
            "conclusion": "Hospital B is closest (18 min), but Hospital C has the best mix of resources, ICU, beds, and traffic access, scoring 85/100."
        }

    # Alias
    get_sample_demo_data = get_sample_data
