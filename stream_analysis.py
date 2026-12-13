import pandas as pd
from scipy import stats
from pathlib import Path

df = pd.read_csv("Processed_Data/benign-training.csv")
df = df[df["label"] == 0]

features = [
    "delta_stNum",
    "delta_sqNum",
    "delta_T",
    "packet_rate"
]

keys = ["Source", "Destination", "gocbRef"]

results = []

for i, (key, group) in enumerate(df.groupby(keys), 1):

    print("\n" + "=" * 50)
    print("GOOSE Stream:", i)
    print("Source:", key[0])
    print("Destination:", key[1])
    print("Total packets:", len(group))

    for feature in features:

        data = group[feature].dropna()

        mean = data.mean()
        std = data.std()

        if len(data) >= 3 and data.nunique() > 1:
            w, p = stats.shapiro(data)
            result = (
                "Rejected" if p < 0.05
                else "Not rejected"
            )
        else:
            w, p = float("nan"), float("nan")
            result = "Not applicable"

        results.append({
            "Stream": i,
            "Source": key[0],
            "Destination": key[1],
            "gocbRef": key[2],
            "Feature": feature,
            "Samples": len(data),
            "Mean": mean,
            "Std": std,
            "W": w,
            "P_value": p,
            "Normality": result
        })

        print(
            f"{feature}: "
            f"Mean={mean:.6f}, "
            f"Std={std:.6f}, "
            f"P={p:.4e}, "
            f"{result}"
        )

output = Path("Results/Stream_Analysis")
output.mkdir(parents=True, exist_ok=True)

pd.DataFrame(results).to_csv(
    output / "stream_statistics.csv",
    index=False
)

print("\nStream analysis completed successfully!")
