import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.metrics import confusion_matrix

folder = Path("Processed_Data")
output = Path("Results/Empirical_CUSUM")
output.mkdir(parents=True, exist_ok=True)

features = [
    "delta_stNum",
    "delta_sqNum",
    "delta_T",
    "packet_rate"
]

keys = ["Source", "Destination", "gocbRef"]

train = pd.read_csv(folder / "benign-training.csv")
train = train.sort_values("EpochArrivalTime")

assert train["label"].eq(0).all()

fit_parts = []
cal_parts = []

for _, group in train.groupby(keys):

    split = int(len(group) * 0.7)

    fit_parts.append(group.iloc[:split])
    cal_parts.append(group.iloc[split:])

fit = pd.concat(fit_parts)
cal = pd.concat(cal_parts)

distributions = {}

for key, group in fit.groupby(keys):

    distributions[key] = {
        feature: np.sort(
            group[feature].dropna().to_numpy()
        )
        for feature in features
    }

def anomaly_score(x, reference):

    if pd.isna(x) or len(reference) == 0:
        return 0.0

    n = len(reference)

    lower = (
        np.searchsorted(reference, x, side="right") + 1
    ) / (n + 1)

    upper = (
        n - np.searchsorted(reference, x, side="left") + 1
    ) / (n + 1)

    p = min(1.0, 2 * min(lower, upper))

    return -np.log(p)

k = 1.5

def detect(df, h):

    df = df.sort_values(
        "EpochArrivalTime",
        kind="stable"
    ).reset_index(drop=True).copy()

    df["cusum_score"] = 0.0
    df["prediction"] = 0

    for key, group in df.groupby(keys):

        if key not in distributions:
            df.loc[group.index, "prediction"] = 1
            continue

        cumulative = np.zeros(len(features))

        for idx, row in group.iterrows():

            scores = np.array([
                anomaly_score(
                    row[feature],
                    distributions[key][feature]
                )
                for feature in features
            ])

            cumulative = np.maximum(
                0, cumulative + scores - k
            )

            score = cumulative.max()

            df.at[idx, "cusum_score"] = score

            if score > h:

                df.at[idx, "prediction"] = 1
                cumulative[:] = 0

    return df

target_fpr = 0.01
h = 5.0

for _ in range(30):

    validation = detect(cal, h)

    calibration_fpr = validation["prediction"].mean()

    if calibration_fpr <= target_fpr:
        break

    h *= 1.5

else:
    raise RuntimeError("Calibration target not reached")

print("Reference value k:", k)
print("Calibrated threshold h:", h)
print("Calibration FPR:", calibration_fpr)

datasets = [
    "bening-testing",
    "naive",
    "stealthy",
    "ss-aware"
]

results = []

for name in datasets:

    df = pd.read_csv(folder / f"{name}.csv")

    df = detect(df, h)

    tn, fp, fn, tp = confusion_matrix(
        df["label"],
        df["prediction"],
        labels=[0, 1]
    ).ravel()

    accuracy = (tp + tn) / len(df)

    precision = (
        tp / (tp + fp)
        if tp + fp else np.nan
    )

    recall = (
        tp / (tp + fn)
        if tp + fn else np.nan
    )

    fpr = fp / (fp + tn)

    f1 = (
        2 * tp / (2 * tp + fp + fn)
        if 2 * tp + fp + fn else np.nan
    )

    print("\n" + "=" * 50)
    print("Dataset:", name)
    print("TP:", tp)
    print("TN:", tn)
    print("FP:", fp)
    print("FN:", fn)

    print(f"Accuracy: {accuracy * 100:.4f}%")
    print(f"Precision: {precision * 100:.4f}%")
    print(f"Recall: {recall * 100:.4f}%")
    print(f"F1 Score: {f1 * 100:.4f}%")
    print(f"FPR: {fpr * 100:.4f}%")

    results.append({
        "Dataset": name,
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "FPR": fpr,
        "Threshold": h
    })

    df.to_csv(
        output / f"{name}_predictions.csv",
        index=False
    )

    plt.figure(figsize=(12, 5))

    plt.plot(
        df.index,
        df["cusum_score"],
        label="Empirical CUSUM score",
        linewidth=1
    )

    plt.axhline(
        h,
        color="red",
        linestyle="--",
        label="Threshold"
    )

    attacks = df[df["label"] == 1]

    plt.scatter(
        attacks.index,
        attacks["cusum_score"],
        color="orange",
        s=8,
        label="Actual attack"
    )

    plt.xlabel("Packet index")
    plt.ylabel("CUSUM statistic")
    plt.title("Empirical CUSUM - " + name)
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        output / f"{name}_cusum.png",
        dpi=300
    )

    plt.close()

pd.DataFrame(results).to_csv(
    output / "empirical_cusum_metrics.csv",
    index=False
)

print("\nEmpirical CUSUM completed successfully!")
