from analysis.build_summary import build_summary
from ppt.ppt_generator import PPTGenerator


summary = build_summary()

ppt = PPTGenerator()

ppt.add_title_slide()

ppt.add_summary_slide(summary)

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

ppt.add_ranking_slide(summary)

ppt.add_conclusion_slide()

path = ppt.save()

print(
    f"\nReport Generated Successfully:\n{path}"
)