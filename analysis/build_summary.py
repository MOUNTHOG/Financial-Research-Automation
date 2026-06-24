import pandas as pd
from pathlib import Path

from analysis.metrics import extract_latest_metrics


def build_summary():

    records = []

    raw_folder = Path("data/raw")

    for file in raw_folder.glob("*_quarterly.csv"):

        ticker = file.stem.replace(
            "_quarterly",
            ""
        )

        df = pd.read_csv(file)

        metrics = extract_latest_metrics(df)

        metrics["Company"] = ticker

        records.append(metrics)

    summary_df = pd.DataFrame(records)

    column_order = [
        "Company",
        "Quarter",
        "Revenue",
        "Operating Profit",
        "Net Profit",
        "OPM",
        "EPS",
        "Revenue Growth %",
        "Profit Growth %"
    ]

    available_columns = [
        col for col in column_order
        if col in summary_df.columns
    ]

    summary_df = summary_df[
        available_columns
    ]

    return summary_df