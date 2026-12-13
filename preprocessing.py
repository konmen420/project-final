
import pandas as pd
import numpy as np
from pathlib import Path

input_folder = Path("Data/xlsx")
output_folder = Path("Processed_Data")
output_folder.mkdir(exist_ok=True)

columns = [
    "gocbRef", "Source", "Destination",
    "stNum", "sqNum", "EpochArrivalTime", "label"
]

stream_keys = ["Source", "Destination", "gocbRef"]

for file in sorted(input_folder.glob("*-raw.xlsx")):

    df = pd.read_excel(file)
    df = df[columns].copy()

    df["label"] = df["label"].astype(int)

    df = df.sort_values(
        "EpochArrivalTime", kind="stable"
    ).reset_index(drop=True)

    grouped = df.groupby(stream_keys)

    df["delta_stNum"] = grouped["stNum"].diff()
    df["delta_sqNum"] = grouped["sqNum"].diff()
    df["delta_T"] = grouped["EpochArrivalTime"].diff()

    df["packet_rate"] = 0

    for _, group in grouped:

        timestamps = group["EpochArrivalTime"].to_numpy()

        left = np.searchsorted(
            timestamps,
            timestamps - 1.0,
            side="right"
        )

        rate = np.arange(len(timestamps)) - left + 1

        df.loc[group.index, "packet_rate"] = rate

    df["valid_delta"] = df["delta_T"].notna()

    output_file = output_folder / (
        file.stem.replace("-raw", "") + ".csv"
    )

    df.to_csv(output_file, index=False)

    print("\n" + "=" * 50)
    print("Dataset:", file.name)
    print("Total packets:", len(df))
    print("Normal packets:", (df["label"] == 0).sum())
    print("Attack packets:", (df["label"] == 1).sum())
    print("GOOSE streams:", grouped.ngroups)

    print("\nExtracted Features:")

    print(df[[
        "stNum", "sqNum", "delta_stNum",
        "delta_sqNum", "delta_T",
        "packet_rate", "label"
    ]].head(10))

    print("\nFeature Statistics:")

    print(df[[
        "delta_stNum", "delta_sqNum",
        "delta_T", "packet_rate"
    ]].describe())

    print("\nSaved:", output_file)

print("\nPreprocessing completed successfully!")
