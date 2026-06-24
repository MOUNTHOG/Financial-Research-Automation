from analysis.build_summary import build_summary
from visualization.charts import ChartGenerator

summary = build_summary()

chart = ChartGenerator()

chart.revenue_chart(summary)
chart.profit_chart(summary)
chart.margin_chart(summary)

print("Charts Generated Successfully")