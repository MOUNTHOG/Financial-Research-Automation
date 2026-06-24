from analysis.build_summary import build_summary
import os

# os.makedirs(
#     "data/processed",
#     exist_ok=True
# )

summary = build_summary()

print(summary)

summary.to_csv(
    "data/processed/company_summary.csv",
    index=False
)

print("\nSaved successfully!")