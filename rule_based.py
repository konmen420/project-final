import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

folder = Path("Processed_Data")
output = Path("Results/Rule_Based")
output.mkdir(parents=True, exist_ok=True)

train = pd.read_csv(folder / "benign-training.csv")

whitelist = set(train["Source"])

datasets = [
    "bening-testing",
    "naive",
    "stealthy",
    "ss-aware"
]

results = []

for name in datasets:

    df = pd.read_csv(folder / f"{name}.csv")

    df = df.sort_values(
        "EpochArrivalTime",
        kind="stable"
    ).reset_index(drop=True)

    df["source_rate"] = 0

    for _, group in df.groupby("Source"):

        t = group["EpochArrivalTime"].to_numpy()

        left = np.searchsorted(
            t, t - 1.0, side="right"
        )

        rate = np.arange(len(t)) - left + 1

        df.loc[group.index, "source_rate"] = rate

    df["mac_anomaly"] = ~df["Source"].isin(whitelist)

    df["state_anomaly"] = df["delta_stNum"] > 50

    df["replay_anomaly"] = (
        (df["delta_stNum"] <= 0) &
        (df["sqNum"] == 0)
    )

    df["flood_anomaly"] = df["source_rate"] > 20

    rules = [
        "mac_anomaly",
        "state_anomaly",
        "replay_anomaly",
        "flood_anomaly"
    ]

    df["prediction"] = df[rules].any(axis=1).astype(int)

    y_true = df["label"].astype(int)
    y_pred = df["prediction"]

    tn, fp, fn, tp = confusion_matrix(
        y_true, y_pred, labels=[0, 1]
    ).ravel()

    accuracy = accuracy_score(y_true, y_pred)

    precision = precision_score(
        y_true, y_pred, zero_division=0
    )

    recall = recall_score(
        y_true, y_pred, zero_division=0
    )

    f1 = f1_score(
        y_true, y_pred, zero_division=0
    )

    fpr = fp / (fp + tn) if fp + tn else 0

    print("\n" + "=" * 50)
    print("Dataset:", name)
    print("Total packets:", len(df))
    print("True Positive:", tp)
    print("True Negative:", tn)
    print("False Positive:", fp)
    print("False Negative:", fn)
    print(f"Accuracy: {accuracy * 100:.4f}%")
    print(f"False Positive Rate: {fpr * 100:.4f}%")

    if y_true.sum() > 0:
        print(f"Precision: {precision * 100:.4f}%")
        print(f"Recall: {recall * 100:.4f}%")
        print(f"F1 Score: {f1 * 100:.4f}%")
    else:
        print("Attack detection metrics: N/A")

    results.append({
        "Dataset": name,
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Accuracy": accuracy,
        "Precision": precision if y_true.sum() else np.nan,
        "Recall": recall if y_true.sum() else np.nan,
        "F1": f1 if y_true.sum() else np.nan,
        "FPR": fpr
    })

    df.to_csv(
        output / f"{name}_predictions.csv",
        index=False
    )

pd.DataFrame(results).to_csv(
    output / "rule_based_metrics.csv",
    index=False
)

print("\nRule-based detection completed successfully!")
