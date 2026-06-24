import pandas as pd

from analysis.metrics import extract_latest_metrics


df = pd.read_csv(
    "data/raw/INFY_quarterly.csv"
)

result = extract_latest_metrics(df)

print(result)