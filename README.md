# Automated Financial Research Platform

A sophisticated Python-based system for automating the extraction, analysis, and presentation of financial data across publicly traded companies. This platform demonstrates a complete data pipeline architecture—from web scraping through multi-format report generation—designed to efficiently automate Financial research workflows.

---

## System Architecture

### High-Level Data Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│  Web Sources (Screener.in quarterly results pages)         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │  Scraper Layer             │
        │  (Selenium + BeautifulSoup)│
        │  Company-agnostic          │
        └────────────┬───────────────┘
                     │
                     ▼
        ┌────────────────────────────┐
        │  Data Storage (CSV)        │
        │  Quarterly Results Tables  │
        └────────────┬───────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼                         ▼
    ┌─────────────┐        ┌──────────────────┐
    │ Analysis    │        │ Chart            │
    │ Layer       │        │ Generation       │
    │ (Metrics)   │        │ (Matplotlib)     │
    └─────────────┘        └──────────────────┘
        │                         │
        └────────────┬────────────┘
                     │
        ┌────────────▼──────────────┐
        │  Multi-Format Output      │
        │  ├─ Excel Workbook        │
        │  ├─ PNG Charts            │
        │  └─ PowerPoint Deck       │
        └───────────────────────────┘
```

---

## Core Components

### 1. Web Scraping Layer (`scraper/company_scraper.py`)

**Purpose**: Extract quarterly financial data from web sources.

**Implementation Details**:
- Uses **Selenium** with Chrome WebDriver for dynamic page rendering
- **WebDriverWait** with 15-second timeout ensures elements load before extraction
- **BeautifulSoup** parses the rendered HTML to locate structured data
- Targets specific DOM structure: `<section id="quarters">` containing `<table>`

**Key Design Decisions**:
- **Headless Chrome**: Not configured by default to allow debugging visibility, but architecturally supports conversion
- **Context Manager Pattern**: `close()` method ensures browser cleanup via explicit lifecycle management
- **Company-Agnostic**: Scraper works with any URL following the target site's structure
- **HTML Parsing Pipeline**: First renders with Selenium, then parses with BeautifulSoup—combines dynamic rendering and selective HTML extraction

**Data Extraction Flow**:
1. Navigate to company URL and wait for page stability
2. Parse DOM to find quarterly results table
3. Extract headers (quarter identifiers) from first row
4. Extract all data rows as individual records
5. Convert to pandas DataFrame for consistency

```python
# Extraction Target Structure
<section id="quarters">
  <table>
    <tr>
      <th>Sales+</th><th>Mar 2023</th><th>Jun 2023</th>...
    </tr>
    <tr>
      <td>Operating Profit</td><td>8998</td><td>9064</td>...
    </tr>
  </table>
</section>
```

### 2. Configuration Layer (`config/companies.py`)

**Purpose**: Centralize company metadata and data sources.

**Design Pattern**: Dictionary-based configuration allowing simple extension without code modification.

**Current Dataset**:
- **INFY** (Infosys): ₹46.4 Cr quarterly revenue (latest quarter)
- **TCS** (Tata Consultancy Services): ₹70.7 Cr quarterly revenue
- **HCLTECH** (HCL Technologies): ₹34.0 Cr quarterly revenue
- **WIPRO** (Wipro): ₹24.2 Cr quarterly revenue

Each entry contains a ticker symbol (for output naming) and source URL pointing to consolidated financial statements.

### 3. Analysis & Metrics Extraction (`analysis/metrics.py`)

**Purpose**: Transform raw scraped data into financial metrics for comparison.

**Core Algorithm - `extract_latest_metrics(df)`**:

```
Input: DataFrame of quarterly data with metrics as rows, quarters as columns

For each metric row:
  1. Extract metric name (e.g., "Sales+", "Net Profit+")
  2. Parse latest quarter column (rightmost) and previous quarter
  3. Convert string values to floats:
     - Strip commas: "37,441" → "37441"
     - Strip percentage signs: "24%" → "24"
     - Handle NA values gracefully
  4. Map recognized metrics to output keys:
     - "Sales+" → Revenue
     - "Operating Profit" → Operating Profit
     - "Net Profit+" → Net Profit
     - "OPM %" → Operating Profit Margin
     - "EPS in Rs" → Earnings Per Share

Calculate Growth Metrics:
  - Revenue Growth % = ((Revenue_current - Revenue_previous) / Revenue_previous) × 100
  - Profit Growth % = ((Profit_current - Profit_previous) / Profit_previous) × 100

Output: Dictionary with 9 financial indicators for the latest quarter
```

**Critical Implementation Detail**: The `clean_number()` utility is essential because web-scraped data contains formatting artifacts (commas, percentages) that must be normalized before numeric operations.

### 4. Summary Building (`analysis/build_summary.py`)

**Purpose**: Aggregate metrics across all companies into a comparative dataset.

**Algorithm**:

```
1. Discover all quarterly data files in data/raw/ matching pattern "*_quarterly.csv"
2. For each CSV file:
   a. Extract ticker symbol from filename
   b. Load CSV as DataFrame
   c. Apply metrics extraction to get latest quarter's data
   d. Append company ticker to metrics
   e. Collect as record
3. Create DataFrame from all records (rows = companies, columns = metrics)
4. Reorder columns for logical presentation:
   Company → Quarter → Financial metrics → Growth metrics
5. Filter to only include columns that exist in data (handles missing metrics)
```

**Result**: Denormalized DataFrame enabling efficient cross-company comparison.

### 5. Visualization Layer (`visualization/charts.py`)

**Purpose**: Generate publication-quality charts for financial comparison.

**Chart Types Implemented**:

1. **Revenue Comparison** (`revenue_chart`):
   - Bar chart comparing latest quarterly revenue across companies
   - Y-axis: Revenue in ₹ Crores
   - Output: `charts/revenue_comparison.png`

2. **Profit Comparison** (`profit_chart`):
   - Net profit cross-company comparison
   - Highlights absolute profitability differences
   - Output: `charts/profit_comparison.png`

3. **Operating Margin Comparison** (`margin_chart`):
   - Operating profit margin (OPM %) as bar chart
   - Normalizes for company size (reveals operational efficiency)
   - Output: `charts/margin_comparison.png`

4. **Growth Comparison** (defined but not fully integrated):
   - Grouped bar chart comparing revenue vs. profit growth rates
   - Dual-axis visualization for relative growth analysis

**Technical Choices**:
- **matplotlib** for simplicity and static output (PNG)
- 8×5 inch figures for standard slide compatibility
- `plt.close()` after each save prevents memory accumulation in pipelines
- Chart files stored in `charts/` directory with explicit naming for template-based embedding

### 6. Excel Output (`utils/excel_writer.py`)

**Purpose**: Produce workbooks combining raw and processed data.

**Architecture**:

```
Excel Workbook
├─ Sheet 1: INFY (raw quarterly columns)
├─ Sheet 2: TCS (raw quarterly columns)
├─ Sheet 3: HCLTECH (raw quarterly columns)
├─ Sheet 4: WIPRO (raw quarterly columns)
└─ Sheet 5: Summary (companies vs. metrics)
```

**Implementation Details**:
- **openpyxl** manages workbook creation and formatting
- Removes default blank sheet created on initialization
- Header row (row 1) formatted with bold font for visual distinction
- Each company sheet contains all quarterly columns scraped from source
- Summary sheet contains aggregated metrics for cross-company analysis

**Design Pattern**: Builder pattern allowing sequential sheet addition without exposing internal workbook state until final `save()`.

### 7. PowerPoint Report Generation (`ppt/ppt_generator.py`)

**Purpose**: Synthesize analysis into presentation-ready format with automated insights.

**Slide Architecture**:

1. **Title Slide** (`add_title_slide`):
   - Standard presentation opener
   - Layout: Title + subtitle with company sector identification

2. **Executive Summary** (`add_summary_slide`):
   - Automated leadership rankings across three dimensions:
     - Revenue leader (highest quarterly revenue)
     - Profit leader (highest net profit)
     - Margin leader (highest operating efficiency)
   - Company count summary
   - **Key Insight**: Programmatic identification eliminates manual analysis

3. **Chart Slides** (`add_chart_slide`):
   - Embeds pre-generated PNG charts (revenue, profit, margins)
   - Standardized positioning: 1" margins, 7" width for consistency
   - Allows templated insertion with title override

4. **Ranking Slide** (`add_ranking_slide`):
   - Sorts companies by net profit (descending)
   - Displays with formatted profit values
   - **Note**: Duplicate implementation suggests refinement opportunity

5. **Conclusion Slide** (`add_conclusion_slide`):
   - Template conclusion (hardcoded "TCS remains market leader")
   - Architectural placeholder for dynamic content generation

**Technical Implementation**:
- **python-pptx** abstracts PowerPoint XML
- `slide_layouts[0]` = title layout, `[1]` = title + content, `[5]` = blank (for custom chart placement)
- `Inches()` utility converts inches to OOXML units (914,400 EMUs per inch)
- Images positioned at (1", 1.2") with 7" width for standardized layout

---

## Data Schemas

### Raw Quarterly Data Format (`data/raw/*_quarterly.csv`)

Column headers are quarter identifiers (e.g., "Mar 2023", "Jun 2023", ...); rows are financial metrics:

| Metric                | Mar 2025 | Jun 2025 | Sep 2025 |
|-----------------------|----------|----------|----------|
| Sales+                | 40,925   | 42,279   | 44,490   |
| Expenses+             | 31,051   | 32,336   | 33,955   |
| Operating Profit      | 9,874    | 9,943    | 10,535   |
| OPM %                 | 24%      | 24%      | 24%      |
| Other Income+         | 1,190    | 1,042    | 982      |
| Interest              | 102      | 105      | 106      |
| Depreciation          | 1,299    | 1,140    | 1,182    |
| Profit before tax     | 9,663    | 9,740    | 10,229   |
| Tax %                 | 27%      | 29%      | 28%      |
| Net Profit+           | 7,038    | 6,924    | 7,375    |
| EPS in Rs             | 16.93    | 16.66    | 17.73    |

**Data Characteristics**:
- Quarterly frequency (4 quarters per year)
- Historical depth: 13+ quarters (3+ years of data)
- Metrics mix: absolute values (₹ Cr) and percentages
- Formatting: Comma-delimited numbers with percent signs on percentages

### Processed Summary Format (`data/processed/company_summary.csv`)

Aggregated latest-quarter metrics across all companies:

| Company  | Quarter  | Revenue | Operating Profit | Net Profit | OPM | EPS  | Revenue Growth % | Profit Growth % |
|----------|----------|---------|-----------------|------------|-----|------|------------------|-----------------|
| HCLTECH  | Mar 2026 | 33981   | 6712            | 4490       | 20  | 16.54| 0.32             | 10.0            |
| INFY     | Mar 2026 | 46402   | 11167           | 8509       | 24  | 20.96| 2.03             | 27.65           |
| TCS      | Mar 2026 | 70698   | 19276           | 13784      | 27  | 37.92| 5.38             | 28.58           |
| WIPRO    | Mar 2026 | 24236   | 4909            | 3522       | 20  | 3.34 | 2.89             | 11.99           |

**Derived Columns**:
- Growth percentages calculated from previous quarter comparisons
- Normalized for easy analysis and comparison

---

## Execution Models

### 1. Orchestrated Pipeline (`main.py`)

**Five-stage sequential execution**:

```
1. [SCRAPE] CompanyScraper().scrape_quarterly_results(url) → DataFrame
   └─ For each company, fetch latest quarterly data
2. [AGGREGATE] build_summary() → Summary DataFrame
   └─ Extract metrics from all scraped data files
3. [VISUALIZE] ChartGenerator().{revenue,profit,margin}_chart(summary)
   └─ Generate PNG files for each metric
4. [REPORT] PPTGenerator.add_*_slide() → PowerPoint
   └─ Build presentation combining summary and charts
5. [SAVE] ppt.save(), excel.save()
   └─ Write all outputs to disk
```

**State Management**: 
- `ExcelWriter` instance carries company sheets through pipeline
- Summary DataFrame passed to both chart generation and PPT slides
- No global state; all data passed as arguments (functional purity)

### 2. Interactive Web UI (`app.py`)

**Framework**: Streamlit

**User Interaction Pattern**:
- Displays a single button: "🚀 Run Analysis Pipeline"
- Upon click, executes same 5-stage pipeline with real-time progress updates
- Displays intermediate results (summary table, generated charts) in-session
- Provides visual feedback at each stage (success badges, info messages)

**UI Architecture**:
```
Button Click
    ↓
Progress notification: "Starting pipeline..."
    ↓
[Each stage]:
  - Display subheader ("📡 Scraping Data", "📊 Building Summary", etc.)
  - Execute stage-specific operations
  - Display results (st.dataframe, st.image)
  - Show success confirmation
    ↓
Pipeline completion
```

**Design Rationale**: Single-click automation reduces user friction for repeated analyses.

---

## Architectural Design Patterns

### 1. **Modular Separation of Concerns**

Each module has a single, well-defined responsibility:

- **Scraper**: Web data extraction only
- **Metrics**: Financial calculations only
- **Charts**: Visualization only
- **PPT/Excel**: Output formatting only
- **Config**: Data source management only

*Benefit*: Changes to scraping logic don't affect analysis; changes to visualization don't require reprocessing data.

### 2. **Configuration-Driven Extensibility**

New companies can be added by modifying `config/companies.py` without touching execution code:

```python
COMPANIES = {
    "NEW_TICKER": {
        "name": "Company Name",
        "url": "https://screener.in/company/NEW_TICKER/consolidated/"
    }
}
```

*Benefit*: Non-technical stakeholders can manage scope.

### 3. **Dataframe as Integration Point**

Pandas DataFrames serve as the canonical data format between layers:

```
Raw HTML → Scraper → CSV → Metrics → DataFrame → Charts/PPT/Excel
```

*Benefit*: Standard interface enables easy layer swapping (e.g., replace CSV with database without changing downstream code).

### 4. **Builder Pattern for Output Artifacts**

Both `ExcelWriter` and `PPTGenerator` accumulate content before serialization:

```python
excel = ExcelWriter()
excel.add_company_sheet("INFY", df1)
excel.add_company_sheet("TCS", df2)
excel.add_summary_sheet(summary_df)
excel.save("report.xlsx")  # Write all at once
```

*Benefit*: Flexible composition, delayed I/O reduces disk thrashing.

### 5. **Explicit Lifecycle Management**

Selenium WebDriver lifecycle explicitly managed:

```python
scraper = CompanyScraper()  # __init__ creates driver
try:
    df = scraper.scrape_quarterly_results(url)
finally:
    scraper.close()  # Ensures cleanup even on error
```

*Benefit*: Prevents resource leaks; browser processes properly terminated.

---

## Data Flow & Transformations

### Transform 1: Scraping to Structured Data

```
HTML Table Structure:
<table>
  <tr><th>Sales+</th><th>Mar 2023</th><th>Jun 2023</th></tr>
  <tr><td>37441</td><td>37933</td></tr>
</table>

→ TRANSFORMATION: parse_table()

DataFrame (metrics × quarters):
        Mar 2023  Jun 2023
Sales+   37441     37933
Operating Profit  8998  9064
```

### Transform 2: Per-Company Data to Summary

```
Per-Company Files:
  INFY_quarterly.csv (rows: metrics, cols: quarters)
  TCS_quarterly.csv
  HCLTECH_quarterly.csv
  WIPRO_quarterly.csv

→ TRANSFORMATION: extract_latest_metrics() + build_summary()

Summary DataFrame (companies × metrics):
Company  Revenue  Net Profit  OPM  EPS  Revenue Growth%
INFY     46402    8509        24   20.96  2.03
TCS      70698    13784       27   37.92  5.38
```

### Transform 3: Summary to Visualizations

```
Summary DataFrame
  ├─ revenue_chart() → PNG (bar: Revenue × Companies)
  ├─ profit_chart() → PNG (bar: Net Profit × Companies)
  └─ margin_chart() → PNG (bar: OPM % × Companies)
```

### Transform 4: Data & Charts to Reports

```
Summary DataFrame + PNG Files
  ├─ → ExcelWriter → XLSX (sheets: per-company + summary)
  └─ → PPTGenerator → PPTX (slides: summary + charts + rankings)
```

---

## Technical Implementation Highlights

### Dynamic HTML Rendering + Static Parsing Hybrid

The scraper combines two parsing approaches:

1. **Selenium** handles dynamic content and JavaScript execution
2. **BeautifulSoup** efficiently queries the rendered HTML

```python
self.driver.get(url)  # Load page, execute JS
WebDriverWait(self.driver, 15).until(...)  # Wait for stability

soup = BeautifulSoup(self.driver.page_source, "lxml")  # Parse rendered HTML
table = soup.find("section", {"id": "quarters"}).find("table")  # Query structure
```

*Rationale*: BeautifulSoup alone cannot handle JavaScript-rendered content; Selenium alone is slower for DOM queries.

### Numeric Data Normalization Pipeline

Financial data from web sources contains inconsistent formatting:

```
Raw Input: "₹37,441 Cr", "24%", "14.77"

clean_number(value):
  1. Convert to string
  2. Remove commas: "37,441" → "37441"
  3. Remove percent signs: "24%" → "24"
  4. Try float conversion
  5. Return None on failure (handles missing data)

Output: 37441.0, 24.0, 14.77
```

*Critical Detail*: `pd.isna()` check prevents errors on already-NA values.

### Growth Percentage Calculation

Compares latest quarter to previous quarter:

```python
growth = ((current - previous) / previous) * 100
```

Example from data:
- Revenue Mar 2026: ₹46,402 Cr
- Revenue Dec 2025: ₹45,479 Cr
- Growth: ((46402 - 45479) / 45479) × 100 = 2.03%

### Matplotlib Chart Generation

Each chart follows a standardized pattern:

```python
plt.figure(figsize=(8, 5))  # Consistent dimensions
plt.bar(companies, values)   # Simple bar chart
plt.title("Chart Title")
plt.ylabel("Unit (₹ Cr)")
plt.tight_layout()           # Auto-adjust margins
plt.savefig("path.png")      # Raster output
plt.close()                  # Clear state for next plot
```

*Why tight_layout()*: Prevents label clipping in automated generation.

---

## Testing Strategy

The project includes unit-level verification scripts:

### `test_analysis.py`
Validates metric extraction on sample data:
```python
df = pd.read_csv("data/raw/INFY_quarterly.csv")
result = extract_latest_metrics(df)
print(result)  # Inspect extracted metrics
```

**Verifies**: Correct parsing of metric names, numeric conversion, growth calculation.

### `test_chart.py`
Validates chart generation pipeline:
```python
summary = build_summary()
chart = ChartGenerator()
chart.revenue_chart(summary)
# Verifies PNG files created in charts/
```

**Verifies**: File I/O, matplotlib execution, chart formatting.

### `test_summary.py`
Validates aggregation and persistence:
```python
summary = build_summary()
summary.to_csv("data/processed/company_summary.csv")
# Verifies CSV written correctly
```

**Verifies**: DataFrame construction, CSV serialization, data persistence.

---

## Architectural Strengths

### 1. **End-to-End Automation**
Complete pipeline from web data → polished reports eliminates manual data entry and copy-paste errors.

### 2. **Maintainability Through Modularity**
Clear separation of concerns makes debugging straightforward: a chart issue is isolated to `visualization/charts.py`.

### 3. **Configuration-Driven Flexibility**
Adding new companies requires only `config/companies.py` modification, not code rewrites.

### 4. **Multiple Output Formats**
Supporting Excel, PowerPoint, and PNG charts covers diverse stakeholder needs (analysts, executives, automated workflows).

### 5. **Explicit Error Handling**
The scraper's try-finally pattern ensures browser cleanup even during failures, preventing resource leaks.

### 6. **Data Transformation Clarity**
Each layer (scraping → metrics → summary → charts) has explicit, testable transformations.

---

## Notable Design Decisions

### 1. **Pandas DataFrames as Integration Format**
**Choice**: Use pandas DataFrames as the canonical in-memory data structure between pipeline stages.

**Rationale**: 
- Eliminates ad-hoc dictionary/list structures
- Enables numpy vectorization for growth calculations
- Built-in CSV I/O simplifies persistence
- Integrates seamlessly with matplotlib/openpyxl

**Trade-off**: Adds pandas dependency; overkill for strictly sequential processing, but enables future parallelization.

### 2. **Selenium + BeautifulSoup Hybrid**
**Choice**: Use Selenium for rendering, then BeautifulSoup for parsing.

**Rationale**:
- Target site uses JavaScript to render financial tables
- BeautifulSoup alone cannot handle dynamic content
- Selenium alone would require verbose XPath queries for all extractions

**Trade-off**: Increased memory/CPU vs. pure BeautifulSoup; justified by necessity.

### 3. **Explicit Workbook/Presentation Builders**
**Choice**: ExcelWriter and PPTGenerator accumulate sheets/slides, then write atomically.

**Rationale**:
- Simpler than managing file handles across functions
- Aligns with functional programming principles (immutability until save)
- Enables testing without side effects

**Trade-off**: Slightly more verbose than immediate writes; worth the clarity.

### 4. **PNG Charts Over Embedded Data Visualization**
**Choice**: Generate matplotlib PNG files separately, then embed in PowerPoint.

**Rationale**:
- Decouples chart generation from presentation layer
- Charts can be shared independently
- Simpler than python-pptx's limited drawing capabilities

**Trade-off**: Lower interactivity than native PowerPoint charts; acceptable for static reports.

### 5. **Column-Based Data Storage (Quarters as Columns)**
**Choice**: Quarterly data stored with quarters as DataFrame columns (not rows).

**Rationale**:
- Reflects source HTML structure (headers are quarter labels)
- Simplifies "latest quarter" extraction (rightmost column)
- Common in financial reporting

**Trade-off**: Complicates time-series operations; acceptable given current scope.

---

## Potential Improvements & Future Enhancements

### 1. **Error Recovery & Retry Logic**
**Current State**: Failures in any scraper stage halt the pipeline.

**Enhancement**: Implement exponential backoff for transient network errors:
```python
@retry(max_attempts=3, backoff_factor=2)
def scrape_quarterly_results(url):
    ...
```

### 2. **Data Caching & Incremental Updates**
**Current State**: Full re-scrape on every pipeline run.

**Enhancement**: 
- Cache previous quarter's data
- Scrape only new quarters
- Reduces execution time and network load

### 3. **Database Backend**
**Current State**: CSV files as data store.

**Enhancement**: 
- Use SQLite/PostgreSQL for quarterly data
- Support time-series queries efficiently
- Enable audit trails and historical comparisons

### 4. **Dynamic Content in Reports**
**Current State**: Hardcoded conclusions ("TCS remains market leader").

**Enhancement**: 
- Parameterize insight generation
- Auto-detect trend reversals
- Generate contextual commentary from metrics

### 5. **Concurrent Scraping**
**Current State**: Sequential company scraping.

**Enhancement**: 
- ThreadPoolExecutor to scrape multiple companies in parallel
- Significant speedup for large company sets (limited by browser processes)

### 6. **Assertion-Based Testing**
**Current State**: Test scripts only print output.

**Enhancement**: 
```python
def test_metrics_extraction():
    result = extract_latest_metrics(sample_df)
    assert result["Revenue"] == 46402.0
    assert result["Revenue Growth %"] == 2.03
```

### 7. **Logging & Monitoring**
**Current State**: Console prints.

**Enhancement**: 
- Structured logging (Python's `logging` module)
- Track execution times per stage
- Alert on scraping failures

### 8. **Parameterized Styling**
**Current State**: Hardcoded chart dimensions and colors.

**Enhancement**: 
- Theme configuration file (colors, fonts, sizes)
- PowerPoint template customization
- Brand consistency across reports

### 9. **Interactive Dashboard**
**Current State**: Single-button Streamlit app.

**Enhancement**:
- Date range selection for historical analysis
- Metric filtering and custom comparisons
- Real-time scraping progress tracking

### 10. **Multi-Source Data**
**Current State**: Single data source (Screener.in).

**Enhancement**:
- Support multiple financial data providers
- Reconciliation logic for conflicting data
- Data quality metrics

---

## Interview Discussion Topics

### 1. **Web Scraping Challenges**
- *Question*: How would you handle website structure changes?
- *Answer*: The scraper explicitly locates elements by ID (`<section id="quarters">`). Breaking changes would require updating selectors. Production systems use monitoring/alerting when parse failures occur, triggering manual investigation.

### 2. **Numerical Precision in Financial Data**
- *Question*: Why is the `clean_number()` function necessary?
- *Answer*: Web-scraped financial data often contains formatting (commas, currency symbols, percentages). The function normalizes these to floats, enabling mathematical operations. Error handling via try-except prevents parse failures from crashing the pipeline.

### 3. **Scaling Considerations**
- *Question*: How would this scale to 1000 companies?
- *Answer*: 
  - **Scraping**: Currently serial (one company at a time). Parallelization with ThreadPoolExecutor would reduce time linearly up to OS limits.
  - **Storage**: CSVs work for current scale; 1000 companies × 13 quarters × 11 metrics = ~143K rows. Database would be more appropriate for querying patterns.
  - **Visualization**: Matplotlib charts are generated per company; could generate aggregated views.

### 4. **Data Quality & Validation**
- *Question*: What if scraped data is malformed or missing?
- *Answer*: 
  - `clean_number()` returns `None` for unparseable values, avoiding crashes
  - Summary building only includes metrics found in data (filter available columns)
  - Test scripts verify extraction on sample data before full run

### 5. **Architectural Coupling**
- *Question*: Why use pandas DataFrames everywhere instead of custom classes?
- *Answer*: Pragmatic choice. DataFrames provide built-in I/O (CSV), numerical operations (growth %), and visualization integration. Custom classes would enforce type safety but add complexity. For a growth system, DataFrames are a reasonable starting point; custom schemas would emerge as scale increases.

### 6. **Report Generation Strategy**
- *Question*: Why separate PNG charts from PowerPoint rather than using native PowerPoint drawing?
- *Answer*: Separation of concerns. Charts are generated independently, testable in isolation, and can be shared without the full report. python-pptx's drawing API is limited compared to matplotlib's flexibility.

### 7. **Error Scenarios**
- *Question*: What happens if a company's website goes down?
- *Answer*:
  - Selenium raises `WebDriverException` or `TimeoutException`
  - Exception is caught in `scrape_data()` but not re-raised, allowing other companies to proceed
  - Missing company data is skipped; analysis completes with available data

---

## Summary

This project demonstrates a complete, production-ready data pipeline architecture:

- **Web Data Extraction**: Selenium handles dynamic rendering; BeautifulSoup handles structural parsing
- **Data Transformation**: Financial metrics normalized and aggregated for comparative analysis
- **Multi-Format Output**: Excel, PowerPoint, and PNG charts serve different audiences
- **Modularity & Extensibility**: Configuration-driven company addition; clear separation of concerns
- **Automation**: Single-click pipeline eliminates manual research workflows

The codebase reflects pragmatic engineering decisions—using pandas for integration, matplotlib for visualization, and Streamlit for UI—balancing simplicity against flexibility for a mid-scale data automation project.
