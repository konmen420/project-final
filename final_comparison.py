import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

output = Path("Results/Final_Comparison")
output.mkdir(parents=True, exist_ok=True)

files = {
    "Rule-based":
        "Results/Rule_Based/rule_based_metrics.csv",

    "Gaussian CUSUM":
        "Results/Gaussian_CUSUM/gaussian_cusum_metrics.csv",

    "Empirical CUSUM":
        "Results/Empirical_CUSUM/empirical_cusum_metrics.csv"
}

frames = []
overall = []

for method, path in files.items():

    df = pd.read_csv(path)
    df["Method"] = method
    frames.append(df)

    tp = df["TP"].sum()
    tn = df["TN"].sum()
    fp = df["FP"].sum()
    fn = df["FN"].sum()

    overall.append({
        "Method": method,
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "Accuracy": 100 * (tp + tn) / (tp + tn + fp + fn),
        "Precision": 100 * tp / (tp + fp),
        "Recall": 100 * tp / (tp + fn),
        "F1": 100 * 2 * tp / (2 * tp + fp + fn),
        "FPR": 100 * fp / (fp + tn)
    })

combined = pd.concat(frames, ignore_index=True)
summary = pd.DataFrame(overall)

combined.to_csv(
    output / "dataset_comparison.csv",
    index=False
)

summary.to_csv(
    output / "overall_comparison.csv",
    index=False
)

print("\nFINAL PERFORMANCE COMPARISON")
print(summary.round(4).to_string(index=False))

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11
})

methods = list(files.keys())

colors = ["#4472C4", "#ED7D31", "#70AD47"]

def save_plot(name):

    plt.tight_layout()

    plt.savefig(
        output / f"{name}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.savefig(
        output / f"{name}.pdf",
        bbox_inches="tight"
    )

    plt.close()

# Graph 1: Attack detection rate

datasets = ["naive", "stealthy", "ss-aware"]
x = np.arange(len(datasets))
width = 0.25

plt.figure(figsize=(9, 5))

for i, method in enumerate(methods):

    df = combined[combined["Method"] == method]
    df = df.set_index("Dataset").loc[datasets]

    recall = 100 * df["TP"] / (df["TP"] + df["FN"])

    bars = plt.bar(
        x + (i - 1) * width,
        recall,
        width,
        label=method,
        color=colors[i]
    )

    plt.bar_label(bars, fmt="%.1f", fontsize=9)

plt.xticks(x, ["Naive", "Stealthy", "SS-aware"])
plt.ylabel("Detection Rate (%)")
plt.ylim(0, 115)
plt.legend()
plt.grid(axis="y", alpha=0.2)

save_plot("01_attack_detection_rate")

# Graph 2: False positive rate

datasets = [
    "bening-testing",
    "naive",
    "stealthy",
    "ss-aware"
]

x = np.arange(len(datasets))

plt.figure(figsize=(10, 5))

for i, method in enumerate(methods):

    df = combined[combined["Method"] == method]
    df = df.set_index("Dataset").loc[datasets]

    fpr = 100 * df["FP"] / (df["FP"] + df["TN"])

    bars = plt.bar(
        x + (i - 1) * width,
        fpr,
        width,
        label=method,
        color=colors[i]
    )

    plt.bar_label(bars, fmt="%.2f", fontsize=8)

plt.xticks(
    x,
    ["Benign", "Naive", "Stealthy", "SS-aware"]
)

plt.ylabel("False Positive Rate (%)")
plt.ylim(0, 3.5)
plt.legend()
plt.grid(axis="y", alpha=0.2)

save_plot("02_false_positive_rate")

# Graph 3: Overall performance

metrics = ["Accuracy", "Precision", "Recall", "F1"]
x = np.arange(len(metrics))

plt.figure(figsize=(10, 5))

for i, method in enumerate(methods):

    row = summary[summary["Method"] == method].iloc[0]

    values = [row[m] for m in metrics]

    bars = plt.bar(
        x + (i - 1) * width,
        values,
        width,
        label=method,
        color=colors[i]
    )

    plt.bar_label(bars, fmt="%.1f", fontsize=8)

plt.xticks(
    x,
    ["Accuracy", "Precision", "Recall", "F1-score"]
)

plt.ylabel("Performance (%)")
plt.ylim(0, 115)
plt.legend()
plt.grid(axis="y", alpha=0.2)

save_plot("03_overall_performance")

# Graph 4: Detected and missed attacks

x = np.arange(len(methods))

plt.figure(figsize=(8, 5))

plt.bar(
    x,
    summary["TP"],
    label="Detected attacks",
    color="#70AD47"
)

plt.bar(
    x,
    summary["FN"],
    bottom=summary["TP"],
    label="Missed attacks",
    color="#C0504D"
)

for i, row in summary.iterrows():

    plt.text(
        i,
        row["TP"] / 2,
        str(row["TP"]),
        ha="center"
    )

    plt.text(
        i,
        row["TP"] + row["FN"] / 2,
        str(row["FN"]),
        ha="center"
    )

plt.xticks(x, methods)
plt.ylabel("Number of Malicious Packets")
plt.ylim(0, 500)
plt.legend()

save_plot("04_detected_vs_missed_attacks")

# Graphs 5-7: Confusion matrices

for i, row in summary.iterrows():

    matrix = np.array([
        [row["TN"], row["FP"]],
        [row["FN"], row["TP"]]
    ], dtype=int)

    plt.figure(figsize=(6, 5))

    plt.imshow(matrix, cmap="Blues")
    plt.colorbar()

    for r in range(2):
        for c in range(2):

            plt.text(
                c, r,
                str(matrix[r, c]),
                ha="center",
                va="center",
                fontsize=15,
                color="white" if matrix[r, c] >
                    matrix.max() / 2 else "black"
            )

    plt.xticks([0, 1], ["Normal", "Attack"])
    plt.yticks([0, 1], ["Normal", "Attack"])

    plt.xlabel("Predicted Label")
    plt.ylabel("Actual Label")
    plt.title(row["Method"])

    save_plot(f"0{i+5}_confusion_matrix")

print("\nFinal comparison completed successfully!")
print("Results saved in:", output)
