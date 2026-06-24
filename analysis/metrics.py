import pandas as pd


def clean_number(value):

    if pd.isna(value):
        return None

    value = str(value)

    value = value.replace(",", "")
    value = value.replace("%", "")

    try:
        return float(value)
    except:
        return None
    
def extract_latest_metrics(df):

    latest_quarter = df.columns[-1]
    previous_quarter = df.columns[-2]

    metrics = {
        "Quarter": latest_quarter
    }

    revenue_current = None
    revenue_previous = None

    profit_current = None
    profit_previous = None

    for _, row in df.iterrows():

        metric_name = str(row.iloc[0]).strip()

        current = clean_number(row[latest_quarter])
        previous = clean_number(row[previous_quarter])

        if metric_name == "Sales+":

            metrics["Revenue"] = current

            revenue_current = current
            revenue_previous = previous

        elif metric_name == "Operating Profit":

            metrics["Operating Profit"] = current

        elif metric_name == "Net Profit+":

            metrics["Net Profit"] = current

            profit_current = current
            profit_previous = previous

        elif metric_name == "OPM %":

            metrics["OPM"] = current

        elif metric_name == "EPS in Rs":

            metrics["EPS"] = current

    if revenue_current and revenue_previous:
        metrics["Revenue Growth %"] = round(
            ((revenue_current - revenue_previous)
             / revenue_previous) * 100,
            2
        )

    if profit_current and profit_previous:
        metrics["Profit Growth %"] = round(
            ((profit_current - profit_previous)
             / profit_previous) * 100,
            2
        )

    return metrics