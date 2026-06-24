from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import pandas as pd

class CompanyScraper:

    def __init__(self):

        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )

    def get_company_name(self, url):

        self.driver.get(url)

        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        h1_tags = self.driver.find_elements(By.TAG_NAME, "h1")

        for tag in h1_tags:
            text = tag.text.strip()

            if text:
                return text

        return "NOT FOUND"
    
    def scrape_quarterly_results(self, url):

        self.driver.get(url)

        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )

        soup = BeautifulSoup(
            self.driver.page_source,
            "lxml"
        )

        quarterly_section = soup.find(
            "section",
            {"id": "quarters"}
        )

        if quarterly_section is None:
            raise Exception(
                "Quarterly Results section not found."
            )

        table = quarterly_section.find("table")

        if table is None:
            raise Exception(
                "Quarterly Results table not found."
            )

        headers = []

        first_row = table.find("tr")

        for th in first_row.find_all(["th", "td"]):
            headers.append(
                th.get_text(strip=True)
            )

        rows = []

        for tr in table.find_all("tr")[1:]:

            cells = tr.find_all(["th", "td"])

            row = [
                cell.get_text(strip=True)
                for cell in cells
            ]

            if row:
                rows.append(row)

        df = pd.DataFrame(
            rows,
            columns=headers
        )

        return df

    def close(self):
        self.driver.quit()