import os
import pandas as pd
import joblib

from sklearn.ensemble import IsolationForest

# =========================
# Load Metrics
# =========================

df = pd.read_csv("data/metrics.csv")

if len(df) < 20:
    print("Not enough data collected yet.")
    exit()

# =========================
# Features for ML
# =========================

features = df[["cpu", "memory"]]

# =========================
# Train Isolation Forest
# =========================

model = IsolationForest(
    contamination=0.05,
    random_state=42
)

model.fit(features)

# Save model
os.makedirs("ml", exist_ok=True)

joblib.dump(
    model,
    "ml/anomaly_model.pkl"
)

# =========================
# Detect Anomalies
# =========================

df["anomaly"] = model.predict(features)

# anomaly score
df["anomaly_score"] = model.decision_function(features)

# =========================
# Extract anomalies
# =========================

anomalies = df[df["anomaly"] == -1].copy()

# =========================
# Severity Classification
# =========================

def classify_severity(row):
    cpu = row["cpu"]
    memory = row["memory"]

    if cpu > 300 or memory > 95:
        return "CRITICAL"

    elif cpu > 150 or memory > 85:
        return "HIGH"

    elif cpu > 80 or memory > 70:
        return "MEDIUM"

    return "LOW"


anomalies["severity"] = anomalies.apply(
    classify_severity,
    axis=1
)

# =========================
# Save anomalies
# =========================

columns_to_save = [
    "timestamp",
    "service",
    "cpu",
    "memory",
    "state",
    "health",
    "severity",
    "anomaly_score"
]

anomalies = anomalies[columns_to_save]

os.makedirs("data", exist_ok=True)

anomalies.to_csv(
    "data/anomalies.csv",
    index=False
)

# =========================
# Console Output
# =========================

print("\n===== ANOMALIES FOUND =====\n")

if len(anomalies) == 0:
    print("No anomalies detected.")

else:
    print(
        anomalies[
            [
                "timestamp",
                "service",
                "cpu",
                "memory",
                "state",
                "health",
                "severity"
            ]
        ].tail(30)
    )

print("\n===== SUMMARY =====\n")

print(f"Total Records: {len(df)}")
print(f"Anomalies Found: {len(anomalies)}")

if len(anomalies) > 0:
    print("\nSeverity Distribution:\n")
    print(
        anomalies["severity"].value_counts()
    )

print("\nModel saved to: ml/anomaly_model.pkl")
print("Anomalies saved to: data/anomalies.csv")