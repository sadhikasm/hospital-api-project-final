# =========================
# STEP 1: IMPORT LIBRARIES
# =========================
import pandas as pd
import numpy as np
import random
import pickle

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


# =========================
# STEP 2: LOAD DATASET
# =========================
data = pd.read_csv("healthcare_dataset.csv")


# =========================
# STEP 3: ADD FEATURE NOISE
# =========================
np.random.seed(42)

data["bed_occupancy"] += np.random.randint(-12, 12, len(data))
data["icu_usage"] += np.random.randint(-12, 12, len(data))
data["equipment_usage"] += np.random.randint(-12, 12, len(data))

data["bed_occupancy"] = data["bed_occupancy"].clip(0, 100)
data["icu_usage"] = data["icu_usage"].clip(0, 100)
data["equipment_usage"] = data["equipment_usage"].clip(0, 100)


# =========================
# STEP 4: CREATE LABELS
# =========================
def get_status(row):
    bed = row["bed_occupancy"]
    icu = row["icu_usage"]
    equip = row["equipment_usage"]

    if bed > 88 and icu > 90:
        return "CRITICAL"
    elif icu > 82:
        return "CRITICAL"
    elif bed > 58:
        return "WARNING"
    elif equip > 72:
        return "WARNING"
    else:
        return "NORMAL"

data["status"] = data.apply(get_status, axis=1)


# =========================
# STEP 5: ADD LABEL NOISE
# =========================
def add_label_noise(label):
    if random.random() < 0.18:
        return random.choice(["NORMAL", "WARNING", "CRITICAL"])
    return label

data["status"] = data["status"].apply(add_label_noise)


# =========================
# STEP 6: FEATURES & TARGET
# =========================
X = data[["bed_occupancy", "icu_usage", "equipment_usage"]]
y = data["status"]

le = LabelEncoder()
y_encoded = le.fit_transform(y)


# =========================
# STEP 7: TRAIN TEST SPLIT
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42
)


# =========================
# STEP 8: TRAIN MODELS
# =========================
dt_model = DecisionTreeClassifier(max_depth=4)
rf_model = RandomForestClassifier(n_estimators=60, max_depth=5, random_state=42)

dt_model.fit(X_train, y_train)
rf_model.fit(X_train, y_train)


# =========================
# STEP 9: PREDICTIONS
# =========================
dt_pred = dt_model.predict(X_test)
rf_pred = rf_model.predict(X_test)


# =========================
# STEP 10: EVALUATION
# =========================
print("===== DECISION TREE =====")
print("Accuracy:", accuracy_score(y_test, dt_pred))
print("\nClassification Report:\n", classification_report(y_test, dt_pred, target_names=le.classes_))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, dt_pred))


print("\n\n===== RANDOM FOREST =====")
print("Accuracy:", accuracy_score(y_test, rf_pred))
print("\nClassification Report:\n", classification_report(y_test, rf_pred, target_names=le.classes_))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, rf_pred))


# =========================
# STEP 11: MANUAL TEST
# =========================
sample = [[90, 95, 70]]   # bed, icu, equipment

pred = dt_model.predict(sample)[0]
label = le.inverse_transform([pred])[0]

print("\nManual Prediction:", label)


# =========================
# STEP 12: SAVE MODEL + ENCODER
# =========================
with open("model.pkl", "wb") as f:
    pickle.dump({
        "model": dt_model,
        "label_encoder": le
    }, f)

print("\nModel saved as model.pkl")


# =========================
# STEP 13: OPTIONAL DOWNLOAD (COLAB)
# =========================
try:
    from google.colab import files
    files.download("model.pkl")
except:
    pass