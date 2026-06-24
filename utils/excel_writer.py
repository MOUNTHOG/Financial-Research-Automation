import pandas as pd

class ExcelWriter:

    def __init__(self):
        self.sheets = {}

    def add_company_sheet(self, name, df):
        self.sheets[name] = df

    def add_summary_sheet(self, df):
        self.sheets["Summary"] = df

    def save(self, path):

        with pd.ExcelWriter(path, engine="openpyxl") as writer:

            for sheet_name, df in self.sheets.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)