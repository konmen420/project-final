
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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

output = Path("Results/Gaussian_Analysis")
output.mkdir(parents=True, exist_ok=True)

results = []

for feature in features:

    data = df[feature].dropna().to_numpy()

    mu = np.mean(data)
    sigma = np.std(data, ddof=1)

    statistic, p_value = stats.shapiro(data)

    print("\n" + "=" * 50)
    print("Feature:", feature)
    print("Samples:", len(data))
    print("Mean:", mu)
    print("Standard deviation:", sigma)
    print("Skewness:", stats.skew(data))
    print("Shapiro-Wilk statistic:", statistic)
    print("P-value:", p_value)

    if p_value >= 0.05:
        conclusion = "Normality not rejected"
    else:
        conclusion = "Normality rejected"

    print("Conclusion:", conclusion)

    results.append({
        "Feature": feature,
        "Mean": mu,
        "Standard_Deviation": sigma,
        "Skewness": stats.skew(data),
        "P_value": p_value,
        "Conclusion": conclusion
    })

    plt.figure(figsize=(8, 5))

    plt.hist(
        data,
        bins=40,
        density=True,
        alpha=0.7,
        edgecolor="black",
        label="Actual distribution"
    )

    if sigma > 0:

        x = np.linspace(data.min(), data.max(), 1000)

        plt.plot(
            x,
            stats.norm.pdf(x, mu, sigma),
            linewidth=2,
            label="Gaussian fit"
        )

    plt.xlabel(feature)
    plt.ylabel("Probability Density")
    plt.title("Gaussian Distribution: " + feature)
    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        output / f"{feature}_histogram.png",
        dpi=300
    )

    plt.close()

    plt.figure(figsize=(7, 5))

    stats.probplot(data, dist="norm", plot=plt)

    plt.title("Q-Q Plot: " + feature)
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        output / f"{feature}_qqplot.png",
        dpi=300
    )

    plt.close()

pd.DataFrame(results).to_csv(
    output / "gaussian_statistics.csv",
    index=False
)

print("\nGaussian analysis completed successfully!")
print("Results saved in:", output)
