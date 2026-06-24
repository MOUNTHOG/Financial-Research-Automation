from pptx import Presentation
from pptx.util import Inches
import os


class PPTGenerator:

    def __init__(self):

        self.prs = Presentation()

        os.makedirs(
            "reports",
            exist_ok=True
        )

    def add_title_slide(self):

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[0]
        )

        slide.shapes.title.text = (
            "Automated Financial Research Report"
        )

        slide.placeholders[1].text = (
            "Indian IT Sector Analysis\n"
            "Generated using Python Automation"
        )

    def add_summary_slide(self, summary_df):

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[1]
        )

        slide.shapes.title.text = (
            "Executive Summary"
        )

        content = slide.placeholders[1]

        leader = summary_df.sort_values(
            "Revenue",
            ascending=False
        ).iloc[0]

        profit_leader = summary_df.sort_values(
            "Net Profit",
            ascending=False
        ).iloc[0]

        margin_leader = summary_df.sort_values(
            "OPM",
            ascending=False
        ).iloc[0]

        content.text = (
            f"• Revenue Leader: {leader['Company']}\n"
            f"• Profit Leader: {profit_leader['Company']}\n"
            f"• Margin Leader: {margin_leader['Company']}\n"
            f"• Companies Analyzed: {len(summary_df)}"
        )

    def add_chart_slide(self, title, image_path):

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[5]
        )

        slide.shapes.title.text = title

        slide.shapes.add_picture(
            image_path,
            Inches(1),
            Inches(1.2),
            width=Inches(7)
        )

    def add_ranking_slide(self, summary_df):

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[1]
        )

        slide.shapes.title.text = (
            "Company Ranking"
        )

        ranked = summary_df.sort_values(
            "Net Profit",
            ascending=False
        )

        ranking_text = ""

        for idx, (_, row) in enumerate(
            ranked.iterrows(),
            start=1
        ):
            ranking_text += (
                f"{idx}. {row['Company']} "
                f"(Profit: ₹{row['Net Profit']:,.0f} Cr)\n"
            )

        slide.placeholders[1].text = (
            ranking_text
        )

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[1]
        )

        slide.shapes.title.text = (
            "Company Ranking"
        )

        ranked = summary_df.sort_values(
            "Net Profit",
            ascending=False
        )

        ranking_text = ""

        for idx, row in enumerate(
            ranked.itertuples(),
            start=1
        ):
            ranking_text += (
                f"{idx}. {row.Company}"
                f" (Profit: {row._5:,.0f})\n"
            )

        slide.placeholders[1].text = (
            ranking_text
        )

    def add_conclusion_slide(self):

        slide = self.prs.slides.add_slide(
            self.prs.slide_layouts[1]
        )

        slide.shapes.title.text = (
            "Conclusion"
        )

        slide.placeholders[1].text = (
            "TCS remains the market leader "
            "in revenue and profitability.\n\n"
            "Infosys demonstrates strong growth.\n\n"
            "HCL and Wipro continue to improve "
            "operational efficiency."
        )

    def save(self):

        path = (
            "reports/"
            "Financial_Research_Report.pptx"
        )

        self.prs.save(path)

        return path