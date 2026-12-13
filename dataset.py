import pandas as pd
from pathlib import Path

folder = Path("Data/xlsx")

for file in sorted(folder.glob("*-raw.xlsx")):

    df = pd.read_excel(file)

    print("\n" + "=" * 60)
    print("Dataset:", file.name)
    print("Total rows:", df.shape[0])
    print("Total columns:", df.shape[1])

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nFirst 5 Rows:")
    print(df.head().to_string())

    print("\nMissing Values:")
    print(df.isnull().sum())