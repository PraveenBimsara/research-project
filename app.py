from flask import Flask, request, jsonify
import joblib
import pandas as pd
import time
import json
import os
from datetime import datetime

# -------------------------------
# Flask App
# -------------------------------
app = Flask(__name__)

# -------------------------------
# Load Model and Scaler
# -------------------------------
model = joblib.load("model.pkl")
scaler = joblib.load("scaler.pkl")

# -------------------------------
# Blocked IP Storage
# -------------------------------
BLOCKED_FILE = "blocked_ips.json"

if not os.path.exists(BLOCKED_FILE):
    with open(BLOCKED_FILE, "w") as f:
        json.dump([], f)

def load_blocked_ips():
    with open(BLOCKED_FILE, "r") as f:
        return json.load(f)

def save_blocked_ips(ips):
    with open(BLOCKED_FILE, "w") as f:
        json.dump(ips, f)

# -------------------------------
# Attack Logger
# -------------------------------
def log_attack(ip, endpoint, prediction, latency):
    log_data = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ip": ip,
        "endpoint": endpoint,
        "prediction": int(prediction),
        "latency_ms": round(latency, 2)
    }

    file_exists = os.path.isfile("attack_logs.csv")
    pd.DataFrame([log_data]).to_csv(
        "attack_logs.csv",
        mode="a",
        header=not file_exists,
        index=False
    )

# -------------------------------
# Real-Time Security Middleware
# -------------------------------
@app.before_request
def real_time_security_check():
    start_time = time.time()

    client_ip = request.remote_addr
    endpoint = request.path

    # Block already banned IPs
    blocked_ips = load_blocked_ips()
    if client_ip in blocked_ips:
        return jsonify({"status": "blocked", "message": "Your IP is blocked"}), 403

    # -------------------------------
    # READ RAW JSON BODY SAFELY
    # -------------------------------
    raw_body = request.get_data(as_text=True)

    try:
        data = json.loads(raw_body)
    except:
        data = None

    if data:
        required_features = [
            "size",
            "url_length",
            "url_special_chars",
            "url_query_params",
            "referrer_length",
            "user_agent_length"
        ]

        if all(f in data for f in required_features):

            # Prepare feature vector
            features = {f: float(data[f]) for f in required_features}
            feature_df = pd.DataFrame([features])
            feature_scaled = scaler.transform(feature_df)

            # Predict
            prediction = model.predict(feature_scaled)[0]
            latency = (time.time() - start_time) * 1000

            if prediction == 1:
                blocked_ips.append(client_ip)
                save_blocked_ips(blocked_ips)
                log_attack(client_ip, endpoint, prediction, latency)

                return jsonify({
                    "status": "attack detected",
                    "action": "IP blocked",
                    "latency_ms": round(latency, 2)
                }), 403

    return None

# -------------------------------
# API Endpoints
# -------------------------------
@app.route("/login", methods=["POST"])
def login():
    return jsonify({"message": "Login successful"})

@app.route("/data", methods=["GET"])
def get_data():
    return jsonify({"message": "Accessed secure data"})

@app.route("/")
def home():
    return "API Security System Running"

# -------------------------------
# Run Flask
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
