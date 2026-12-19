
"""Login anomaly detection using Isolation Forest."""

from pathlib import Path
import time
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "login_anomaly_dataset.csv"

FEATURES = [
    "login_hour",
    "failed_attempts",
    "location_change",
    "unknown_device",
    "session_duration"
]


# Load dataset
def load_data():
    df = pd.read_csv(DATA_FILE)

    missing = [col for col in FEATURES if col not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    return df


# Detect anomalies for Streamlit dashboard
def detect_anomalies(data, contamination=0.25):

    results = data.copy()

    missing = [col for col in FEATURES if col not in results.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    model = IsolationForest(
        contamination=contamination,
        random_state=42
    )

    predictions = model.fit_predict(results[FEATURES])

    # -1 = Anomaly, 1 = Normal
    results["is_anomaly"] = predictions == -1

    return results


# Evaluate model
def evaluate_model(y_true, y_pred):

    print("\n========== ISOLATION FOREST EVALUATION ==========")

    print(f"Accuracy  : {accuracy_score(y_true, y_pred) * 100:.2f}%")
    print(f"Precision : {precision_score(y_true, y_pred, zero_division=0) * 100:.2f}%")
    print(f"Recall    : {recall_score(y_true, y_pred, zero_division=0) * 100:.2f}%")
    print(f"F1 Score  : {f1_score(y_true, y_pred, zero_division=0) * 100:.2f}%")

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_true, y_pred))

    print("\nClassification Report:")
    print(classification_report(y_true, y_pred, zero_division=0))


# Standalone model evaluation
if __name__ == "__main__":

    df = load_data()

    if "actual_label" not in df.columns:
        raise ValueError("Dataset must contain actual_label for evaluation.")

    X = df[FEATURES]
    y = df["actual_label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    model = IsolationForest(
        contamination=0.085,
        random_state=42
    )

    start_time = time.time()

    model.fit(X_train)
    predictions = model.predict(X_test)

    execution_time = time.time() - start_time

    predicted_labels = [
        1 if p == -1 else 0 for p in predictions
    ]

    evaluate_model(y_test, predicted_labels)

    print(f"\nExecution Time: {execution_time:.4f} seconds")

    results = X_test.copy()
    results["actual_label"] = y_test
    results["predicted_label"] = predicted_labels
    results["is_anomaly"] = results["predicted_label"] == 1

    output_file = BASE_DIR / "anomaly_detection_results.csv"
    results.to_csv(output_file, index=False)

    print("\nResults saved to:", output_file)
