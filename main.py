import os

from config.companies import COMPANIES
from scraper.company_scraper import CompanyScraper

from analysis.build_summary import build_summary

from visualization.charts import ChartGenerator

from ppt.ppt_generator import PPTGenerator
from utils.excel_writer import ExcelWriter

# def scrape_data():

#     print("\n[1/5] Scraping Company Data...")

#     os.makedirs("data/raw", exist_ok=True)

#     scraper = CompanyScraper()

#     try:

#         for ticker, company in COMPANIES.items():

#             print(f"\nScraping {ticker}...")

#             df = scraper.scrape_quarterly_results(
#                 company["url"]
#             )

#             path = (
#                 f"data/raw/"
#                 f"{ticker}_quarterly.csv"
#             )

#             df.to_csv(
#                 path,
#                 index=False
#             )

#             print(f"Saved -> {path}")

#     finally:
#         scraper.close()

#     print("\nScraping Complete.")


def scrape_data(excel):

    print("\n[1/5] Scraping Company Data...")

    os.makedirs("data/raw", exist_ok=True)

    scraper = CompanyScraper()

    try:

        for ticker, company in COMPANIES.items():

            print(f"\nScraping {ticker}...")

            df = scraper.scrape_quarterly_results(
                company["url"]
            )

            # CSV (optional)
            path = f"data/raw/{ticker}_quarterly.csv"
            df.to_csv(path, index=False)

            # EXCEL ADDITION (NEW)
            excel.add_company_sheet(ticker, df)

            print(f"Saved -> {path}")

    finally:
        scraper.close()

    print("\nScraping Complete.")

# def build_processed_dataset():

#     print("\n[2/5] Building Summary Dataset...")

#     os.makedirs(
#         "data/processed",
#         exist_ok=True
#     )

#     summary = build_summary()

#     output_file = (
#         "data/processed/"
#         "company_summary.csv"
#     )

#     summary.to_csv(
#         output_file,
#         index=False
#     )

#     print(
#         f"Saved -> {output_file}"
#     )

#     return summary
def build_processed_dataset(excel):

    print("\n[2/5] Building Summary Dataset...")

    os.makedirs("data/processed", exist_ok=True)

    summary = build_summary()

    # CSV (optional)
    output_file = "data/processed/company_summary.csv"
    summary.to_csv(output_file, index=False)

    # EXCEL ADDITION (NEW)
    excel.add_summary_sheet(summary)

    print(f"Saved -> {output_file}")

    return summary

def generate_charts(summary):

    print("\n[3/5] Generating Charts...")
    if "Company" not in summary.columns:
        raise ValueError(
            f"Missing 'Company' column. Found columns: {summary.columns}"
        )

    chart = ChartGenerator()

    chart.revenue_chart(summary)

    chart.profit_chart(summary)

    chart.margin_chart(summary)

    print(
        "Charts generated successfully."
    )


def generate_ppt(summary):

    print("\n[4/5] Generating PowerPoint...")

    ppt = PPTGenerator()

    ppt.add_title_slide()

    ppt.add_summary_slide(
        summary
    )

    ppt.add_chart_slide(
        "Revenue Comparison",
        "charts/revenue_comparison.png"
    )

    ppt.add_chart_slide(
        "Profit Comparison",
        "charts/profit_comparison.png"
    )

    ppt.add_chart_slide(
        "Operating Margin Comparison",
        "charts/margin_comparison.png"
    )

    ppt.add_ranking_slide(
        summary
    )

    ppt.add_conclusion_slide()

    report_path = ppt.save()

    print(
        f"Report saved -> {report_path}"
    )

# def main():

#     print(
#         "\n=============================="
#     )

#     print(
#         "FINANCIAL RESEARCH AUTOMATION "
#     )

#     print(
#         "=============================="
#     )

#     scrape_data()

#     summary = build_processed_dataset()

#     generate_charts(summary)

#     generate_ppt(summary)

#     print(
#         "\n[5/5] Pipeline Complete!"
#     )

#     print(
#         "\nGenerated Files:"
#     )

#     print(
#         "data/processed/company_summary.csv"
#     )

#     print(
#         "reports/Financial_Research_Report.pptx"
#     )

def main():

    print("\n==============================")
    print(" Financial RESEARCH AUTOMATION ")
    print("==============================")

    excel = ExcelWriter()   # ✅ CREATE ONCE

    scrape_data(excel)

    summary = build_processed_dataset(excel)

    generate_charts(summary)

    generate_ppt(summary)

    # 🔥 SAVE EXCEL FILE (NEW)
    excel_path = "reports/Financial_Data.xlsx"
    excel.save(excel_path)

    print("\n[5/5] Pipeline Complete!")

    print("\nGenerated Files:")
    print("data/processed/company_summary.csv")
    print("reports/Financial_Data.xlsx")
    print("reports/Financial_Research_Report.pptx")


if __name__ == "__main__":
    main()

