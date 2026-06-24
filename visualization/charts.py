import os
import matplotlib.pyplot as plt


class ChartGenerator:

    def __init__(self):
        os.makedirs("charts", exist_ok=True)

    def revenue_chart(self, df):

        plt.figure(figsize=(8, 5))

        plt.bar(df["Company"], df["Revenue"])

        plt.title("Revenue Comparison")
        plt.ylabel("Revenue (₹ Cr)")

        plt.tight_layout()

        path = "charts/revenue_comparison.png"

        plt.savefig(path)
        plt.close()

        return path

    def profit_chart(self, df):

        plt.figure(figsize=(8, 5))

        plt.bar(df["Company"], df["Net Profit"])

        plt.title("Net Profit Comparison")
        plt.ylabel("Net Profit (₹ Cr)")

        plt.tight_layout()

        path = "charts/profit_comparison.png"

        plt.savefig(path)
        plt.close()

        return path

    def margin_chart(self, df):

        plt.figure(figsize=(8, 5))

        plt.bar(df["Company"], df["OPM"])

        plt.title("Operating Margin Comparison")
        plt.ylabel("OPM %")

        plt.tight_layout()

        path = "charts/margin_comparison.png"

        plt.savefig(path)
        plt.close()

        return path
    
def growth_chart(self, df):

    import matplotlib.pyplot as plt

    plt.figure(figsize=(8,5))

    x = range(len(df))

    width = 0.35

    plt.bar(
        [i-width/2 for i in x],
        df["Revenue Growth %"],
        width,
        label="Revenue Growth"
    )

    plt.bar(
        [i+width/2 for i in x],
        df["Profit Growth %"],
        width,
        label="Profit Growth"
    )

    plt.xticks(x, df["Company"])

    plt.legend()

    plt.title(
        "Growth Comparison"
    )

    path = (
        "charts/growth_comparison.png"
    )

    plt.savefig(path)

    plt.close()

    return path