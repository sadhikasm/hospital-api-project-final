<<<<<<< HEAD
"""
Hospital API — patients (demographics only) + system-wide resource metrics +
ML + fuzzy-inspired scoring (fused), with safety overrides.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import random
import pandas as pd
import os

# ------------------ CONFIG ------------------

FEATURE_COLUMNS = ["bed_occupancy", "icu_usage", "equipment_usage"]

app = Flask(__name__)
CORS(app)

# Safe model loading (important for deployment)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "model.pkl")

with open(model_path, "rb") as f:
    _bundle = pickle.load(f)

model = _bundle["model"]
le = _bundle["label_encoder"]

ALLOWED_DEPARTMENTS = ("ICU", "Emergency", "General", "Surgery")

_SEVERITY = {"NORMAL": 0, "WARNING": 1, "CRITICAL": 2}

# ------------------ CORE LOGIC ------------------

def _merge_status(*labels):
    best = "NORMAL"
    for raw in labels:
        u = str(raw).upper()
        if u in _SEVERITY and _SEVERITY[u] > _SEVERITY[best]:
            best = u
    return best


def ml_predict_status(bed, icu, equip):
    X = pd.DataFrame([[float(bed), float(icu), float(equip)]],
                     columns=FEATURE_COLUMNS)
    pred = model.predict(X)[0]
    return str(le.inverse_transform([pred])[0]).upper()


def fuzzy_status(bed, icu, equip):
    bed, icu, equip = float(bed), float(icu), float(equip)
    score = 0

    if bed > 70: score += 1
    if bed > 85: score += 2

    if icu > 70: score += 2
    if icu > 90: score += 3

    if equip > 75: score += 1
    if equip > 90: score += 2

    if score >= 6:
        return "CRITICAL"
    elif score >= 3:
        return "WARNING"
    else:
        return "NORMAL"


def compute_status(bed, icu, equip):
    ml_s = ml_predict_status(bed, icu, equip)
    fuzzy_s = fuzzy_status(bed, icu, equip)
    status = _merge_status(ml_s, fuzzy_s)

    if icu >= 95 or equip >= 95:
        status = "CRITICAL"

    return status


def explain_status(bed, icu, equip, status):
    if icu >= 95:
        return "ICU capacity reached maximum limit"
    if equip >= 95:
        return "Equipment capacity reached maximum limit"

    if status == "NORMAL":
        return "System operating within safe limits"
    if status == "WARNING":
        return "Resource usage increasing"

    return "Multiple resources nearing capacity"


# ------------------ DATA ------------------

def build_patient(i):
    return {
        "patient_id": f"P{i:03d}",
        "patient_name": f"Patient {i}",
        "age": random.randint(1, 90),
        "department": random.choice(ALLOWED_DEPARTMENTS)
    }


def seed_data():
    random.seed(42)
    return [build_patient(i) for i in range(1, random.randint(80, 100))]


patient_dataset = seed_data()


# ------------------ METRICS ------------------

def compute_metrics(data):
    n = len(data)
    if n == 0:
        return 0, 0, 0

    icu = sum(1 for p in data if p["department"] == "ICU")
    gen = sum(1 for p in data if p["department"] == "General")
    em = sum(1 for p in data if p["department"] == "Emergency")
    surg = sum(1 for p in data if p["department"] == "Surgery")

    icu_pct = min(100, (icu / max(1, int(n * 0.2))) * 100)
    bed_pct = min(100, (gen + em + surg) / n * 100)
    equip_pct = min(100, (icu * 1.5 + surg) / n * 100)

    return round(bed_pct, 2), round(icu_pct, 2), round(equip_pct, 2)


# ------------------ ROUTES ------------------

@app.route("/")
def home():
    return jsonify({
        "message": "Hospital API Running",
        "endpoints": ["/summary", "/data", "/add_patient"]
    })


@app.route("/summary")
def summary():
    bed, icu, eq = compute_metrics(patient_dataset)
    status = compute_status(bed, icu, eq)
    reason = explain_status(bed, icu, eq, status)

    return jsonify({
        "total_patients": len(patient_dataset),
        "bed_occupancy": bed,
        "icu_usage": icu,
        "equipment_usage": eq,
        "status": status,
        "reason": reason
    })


@app.route("/data")
def data():
    return jsonify(patient_dataset)


@app.route("/add_patient", methods=["POST"])
def add_patient():
    data = request.get_json()

    name = data.get("patient_name")
    age = data.get("age")
    dept = data.get("department")

    if not name or dept not in ALLOWED_DEPARTMENTS:
        return jsonify({"error": "Invalid input"}), 400

    record = {
        "patient_id": f"P{len(patient_dataset)+1:03d}",
        "patient_name": name,
        "age": int(age),
        "department": dept
    }

    patient_dataset.append(record)

    return jsonify({"success": True, "patient": record})


# ------------------ RUN ------------------

# ------------------ RUN ------------------

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
=======
"""
Hospital API — patients (demographics only) + system-wide resource metrics +
ML + fuzzy-inspired scoring (fused), with safety overrides.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import random
import pandas as pd
import os

# ------------------ CONFIG ------------------

FEATURE_COLUMNS = ["bed_occupancy", "icu_usage", "equipment_usage"]

app = Flask(__name__)
CORS(app)

# Safe model loading (important for deployment)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "model.pkl")

with open(model_path, "rb") as f:
    _bundle = pickle.load(f)

model = _bundle["model"]
le = _bundle["label_encoder"]

ALLOWED_DEPARTMENTS = ("ICU", "Emergency", "General", "Surgery")

_SEVERITY = {"NORMAL": 0, "WARNING": 1, "CRITICAL": 2}

# ------------------ CORE LOGIC ------------------

def _merge_status(*labels):
    best = "NORMAL"
    for raw in labels:
        u = str(raw).upper()
        if u in _SEVERITY and _SEVERITY[u] > _SEVERITY[best]:
            best = u
    return best


def ml_predict_status(bed, icu, equip):
    X = pd.DataFrame([[float(bed), float(icu), float(equip)]],
                     columns=FEATURE_COLUMNS)
    pred = model.predict(X)[0]
    return str(le.inverse_transform([pred])[0]).upper()


def fuzzy_status(bed, icu, equip):
    bed, icu, equip = float(bed), float(icu), float(equip)
    score = 0

    if bed > 70: score += 1
    if bed > 85: score += 2

    if icu > 70: score += 2
    if icu > 90: score += 3

    if equip > 75: score += 1
    if equip > 90: score += 2

    if score >= 6:
        return "CRITICAL"
    elif score >= 3:
        return "WARNING"
    else:
        return "NORMAL"


def compute_status(bed, icu, equip):
    ml_s = ml_predict_status(bed, icu, equip)
    fuzzy_s = fuzzy_status(bed, icu, equip)
    status = _merge_status(ml_s, fuzzy_s)

    if icu >= 95 or equip >= 95:
        status = "CRITICAL"

    return status


def explain_status(bed, icu, equip, status):
    if icu >= 95:
        return "ICU capacity reached maximum limit"
    if equip >= 95:
        return "Equipment capacity reached maximum limit"

    if status == "NORMAL":
        return "System operating within safe limits"
    if status == "WARNING":
        return "Resource usage increasing"

    return "Multiple resources nearing capacity"


# ------------------ DATA ------------------

def build_patient(i):
    return {
        "patient_id": f"P{i:03d}",
        "patient_name": f"Patient {i}",
        "age": random.randint(1, 90),
        "department": random.choice(ALLOWED_DEPARTMENTS)
    }


def seed_data():
    random.seed(42)
    return [build_patient(i) for i in range(1, random.randint(80, 100))]


patient_dataset = seed_data()


# ------------------ METRICS ------------------

def compute_metrics(data):
    n = len(data)
    if n == 0:
        return 0, 0, 0

    icu = sum(1 for p in data if p["department"] == "ICU")
    gen = sum(1 for p in data if p["department"] == "General")
    em = sum(1 for p in data if p["department"] == "Emergency")
    surg = sum(1 for p in data if p["department"] == "Surgery")

    icu_pct = min(100, (icu / max(1, int(n * 0.2))) * 100)
    bed_pct = min(100, (gen + em + surg) / n * 100)
    equip_pct = min(100, (icu * 1.5 + surg) / n * 100)

    return round(bed_pct, 2), round(icu_pct, 2), round(equip_pct, 2)


# ------------------ ROUTES ------------------

@app.route("/")
def home():
    return jsonify({
        "message": "Hospital API Running",
        "endpoints": ["/summary", "/data", "/add_patient"]
    })


@app.route("/summary")
def summary():
    bed, icu, eq = compute_metrics(patient_dataset)
    status = compute_status(bed, icu, eq)
    reason = explain_status(bed, icu, eq, status)

    return jsonify({
        "total_patients": len(patient_dataset),
        "bed_occupancy": bed,
        "icu_usage": icu,
        "equipment_usage": eq,
        "status": status,
        "reason": reason
    })


@app.route("/data")
def data():
    return jsonify(patient_dataset)


@app.route("/add_patient", methods=["POST"])
def add_patient():
    data = request.get_json()

    name = data.get("patient_name")
    age = data.get("age")
    dept = data.get("department")

    if not name or dept not in ALLOWED_DEPARTMENTS:
        return jsonify({"error": "Invalid input"}), 400

    record = {
        "patient_id": f"P{len(patient_dataset)+1:03d}",
        "patient_name": name,
        "age": int(age),
        "department": dept
    }

    patient_dataset.append(record)

    return jsonify({"success": True, "patient": record})


# ------------------ RUN ------------------

if __name__ == "__main__":
    app.run()
>>>>>>> 12b47c880af29df8b975305b0a2f40865863d823
