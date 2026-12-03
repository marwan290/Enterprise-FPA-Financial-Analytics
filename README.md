# Enterprise FP&A & General Ledger Analytics

**Power BI (PBIP) · Star-schema financial model · Executive FP&A dashboards (2018–2020)**

Portfolio-ready Enterprise Financial Planning & Analysis solution built in **Power BI Desktop Developer Mode (PBIP)**. It turns a multi-sheet general ledger workbook into a governed star schema with signed natural-balance accounting, statement mapping (P&L, Balance Sheet, Cash Flow, SoCE), and a four-page executive report.

| Artifact | Description |
|---|---|
| `Enterprise_FPA_Financial_Analytics.pbip` | Solution entry point (open this in Power BI Desktop) |
| `Enterprise_FPA_Financial_Analytics.SemanticModel/` | TMDL semantic model (tables, relationships, DAX) |
| `Enterprise_FPA_Financial_Analytics.Report/` | PBIR report definition (4 pages + visuals) |
| `Data file for students.xlsx` | Source workbook (`GL`, CoA, Calendar, Territory, CashFlow_St, SoCE_St) |
| `01_power_query_cleaning.m` | Documented Power Query (M) cleaning logic |
| `02_dax_measures.dax` | Full DAX measure library (mirrors `_Measures`) |
| `03_model_and_pbip_updates.md` / `03_dashboard_blueprint.md` | Model & layout design notes |
| `04_visual_build_guide.md` / `05_charts_canvas_guide.md` | Visual binding & canvas repair guide |

---

## 1. Project Overview & Business Problem

Finance and FP&A teams need a single pane of glass for:

- **Profitability** — Revenue, COGS, Gross Profit, Operating Profit (EBIT), Net Profit, and margin %
- **Financial position** — Assets vs Liabilities & Owners Equity (must balance), cash, working capital
- **Liquidity & cash movement** — Operating / Investing / Financing cash flow and closing cash
- **Equity roll-forward** — Statement of Changes in Equity (SoCE)
- **Auditability** — Drill from statement lines to journal-level GL detail

**Scope:** General Ledger and related dimensions covering **2018–2020**, with geography via Territory and full Chart of Accounts hierarchy.

**Source tables (Excel sheets):**

| Sheet | Role |
|---|---|
| `GL` | Fact — journal lines (`EntryNo`, `Date`, `Territory_key`, `Account_key`, `Details`, `Amount`) |
| `Chart of Accounts` | Dimension — Report / Class / SubClass / Account hierarchy + sort keys |
| `Calendar` | Date dimension — Year, Quarter, Month, MonthYear (+ sort columns) |
| `Territory` | Geography — Region, Country |
| `CashFlow_St` | Statement map — CF section / type / subtype → accounts + value logic |
| `SoCE_St` | Equity statement map — type / account → balance logic |

---

## 2. Architecture & Data Modeling

### Star schema

```text
                    Calendar
                       ▲
                       │ Rel_GL_Calendar (GL[Date] → Calendar[Date])
                       │
 Territory ◄────────── GL ──────────► Chart of Accounts
           Rel_GL_Territory              Rel_GL_CoA
           (Territory_key)               (Account_key)

 CashFlow_St / SoCE_St / PnL_Bridge ──► used via TREATAS / SELECTEDVALUE
                                        (no active relationships to GL)
```

**Active relationships (3 only):**

1. `GL[Date]` → `Calendar[Date]`
2. `GL[Account_key]` → `Chart of Accounts[Account_key]`
3. `GL[Territory_key]` → `Territory[Territory_key]`

Statement maps (`CashFlow_St`, `SoCE_St`) and the P&L bridge (`PnL_Bridge`) are **disconnected** and applied in DAX with `TREATAS` / bridge `SWITCH` logic so filters do not incorrectly cascade across statements.

### Sign convention (signed natural balance)

| Nature | Sign in model |
|---|---|
| Sales / inflows (credits that increase profit) | **Positive** |
| Expenses / outflows | **Negative** (do **not** flip signs in Power Query) |
| Balance Sheet | Cumulative through `MAX(Calendar[Date])` |
| Assets vs L&E | `[Total Assets]` ≈ `[Liabilities And Equity]`; tracked by `[Balance Check]` |

Gross Profit / Operating Profit / Net Profit are built by **adding** signed components (e.g. `[Revenue] + [COGS]`), which is correct when COGS is already negative.

### Statement & bridge logic

- **P&L bridge (`PnL_Bridge`)** — ordered steps Revenue → COGS → Gross Profit → OpEx → Operating Profit → Non-Operating → Interest and Tax → Net Profit; measure `[PnL Bridge Amount]`.
- **Cash Flow** — `CashFlow_St` derives Opening / Operating / Investing / Financing / Closing; `[Cash Flow Amount]` aggregates per map row (`SUMX` over `CF_MapKey`).
- **SoCE** — `[SoCE Amount]` aggregates opening / movement / closing by equity map keys.
- **Measure host** — all KPIs live on **`_Measures`** (leading underscore). Table name `Measures` is reserved by Power BI and must not be used.

---

## 3. Data Cleaning & Preprocessing

Implemented in Power Query (M) on each table partition and documented in `01_power_query_cleaning.m`.

Highlights:

- **Parameterized source** — `pDataFilePath` points at `Data file for students.xlsx` (update to your full local path after clone if refresh fails).
- **GL** — promote headers, drop trailing/`Unnamed` columns, typed keys and amounts, keep signed `Amount`.
- **Chart of Accounts** — hierarchy + `ReportSort` / `ClassSort` / account sort columns for matrix order.
- **Calendar** — typed dates; `MonthYearSort` / related sorts so time axes are chronological (not alpha).
- **Territory** — clean Region / Country labels.
- **CashFlow_St / SoCE_St** — derive section, sort, value logic, and sign rules from raw map sheets.
- **Reconciliation mindset** — GL debit/credit cards and `[Total Amount]` support audit; BS `[Balance Check]` flags Assets ≠ L&E.

---

## 4. Key DAX Measures & KPIs (`_Measures`)

| Area | Examples |
|---|---|
| **Core ledger** | `[Total Amount]`, `[Transaction Count]`, `[Debit Amount]`, `[Credit Amount]` |
| **P&L** | `[Revenue]`, `[COGS]`, `[Gross Profit]`, `[Operating Profit]`, `[Net Profit]`, `[Gross Margin Pct]`, `[Operating Margin Pct]`, `[Net Margin Pct]`, `[Actuals]`, `[YoY Variance]`, `[Pct of Revenue]` |
| **Balance Sheet** | `[BS Cumulative Balance]`, `[Total Assets]`, `[Total Liabilities]`, `[Total Equity]`, `[Liabilities And Equity]`, `[Cash Balance]`, `[Working Capital]`, `[Non Current Assets]`, `[Long Term Liabilities]`, `[Balance Check]` |
| **Cash Flow / SoCE** | `[Cash Flow Amount]`, `[Operating Cash Flow]`, `[Investing Cash Flow]`, `[Financing Cash Flow]`, `[Net Cash Flow]`, `[SoCE Amount]` |
| **Time intelligence** | `[Revenue YoY Pct]`, `[Net Profit YoY Pct]`, `[Cash Balance YoY Pct]`, `[PY Amount]`, `[YTD Amount]` |
| **Bridge** | `[PnL Bridge Amount]`, `[Selected Period Label]` |

Full expressions: `02_dax_measures.dax` and `.../tables/_Measures.tmdl`.

---

## 5. Dashboard Pages & Visual Walkthrough

Canvas: **1280 × 720**, Fit to page. Theme: navy / slate primary, teal favorable, crimson unfavorable.

### Page 1 — Executive Summary

KPI cards (Revenue, Gross Profit, Net Profit, Cash Balance + YoY %), monthly Revenue & Net Profit trend, revenue by territory, top expense drivers (`VisualTopN` = 8), margin % trend, territory snapshot table.

### Page 2 — Income Statement

Page filter: `Report = Profit and Loss`. Hierarchical matrix (Class → SubClass → Account → SubAccount) with Actual / PY / YoY / % of Revenue; Revenue→Net Profit waterfall; Gross / Operating / Net margin % trend.

### Page 3 — Balance Sheet & Cash Flow

Separate **Total Assets** vs **Liabilities & Equity** (no combined 2× total). Liquidity / capital structure columns; Cash Flow by section + full CF matrix; SoCE matrix.

### Page 4 — GL Audit

Slicers (Year, Month, Region, Country, Class, Account, Details), transaction/journal/debit/credit/net cards, and GL line table for audit.

### Screenshots (add after publish)

Place PNGs under `docs/screenshots/` and link them here:

```markdown
![Executive Summary](docs/screenshots/01_executive_summary.png)
![Income Statement](docs/screenshots/02_income_statement.png)
![Balance Sheet & Cash Flow](docs/screenshots/03_balance_sheet_cash_flow.png)
![GL Audit](docs/screenshots/04_gl_audit.png)
```

---

## 6. How to Open & Refresh in Power BI Desktop

1. Install a current **Power BI Desktop** build with **PBIP / PBIR** support (Developer mode).
2. Clone this repository and note the folder that contains `Enterprise_FPA_Financial_Analytics.pbip` and `Data file for students.xlsx`.
3. Double-click **`Enterprise_FPA_Financial_Analytics.pbip`** (or File → Open).
4. If refresh fails on the Excel path:
   - **Transform data → Edit parameters** → set `pDataFilePath` to the **full path** of `Data file for students.xlsx` on your machine  
   - Example: `C:\Users\<you>\...\Enterprise-FPA-General-Ledger-Analytics\Data file for students.xlsx`
5. **Home → Refresh** and wait for all queries (`GL`, CoA, Calendar, Territory, CashFlow_St, SoCE_St, `_Measures`, `PnL_Bridge`).
6. Optional: Model view → right-click `Calendar` → **Mark as date table** → `Date`.
7. Smoke-check (unfiltered anchors may vary slightly by Desktop build): Revenue / Net Profit / Cash / Assets ≈ L&E.
8. **File → Save** (`Ctrl+S`).

**Do not** rename `_Measures` to `Measures` — Power BI rejects that table name (`ModelSchemaValidationFailed`).

---

## 7. Repository Hygiene

Ignored via `.gitignore`:

- Power BI local settings & `cache.abf`
- `__pycache__`, virtualenvs, `.env*`
- OS/editor junk, logs
- Duplicate `*.xlsx.zip` archives

Committed source of truth: PBIP + TMDL/PBIR + Excel + M/DAX/docs.

---

## 8. Tech Stack

- Power BI Desktop (PBIP / TMDL / PBIR)
- Power Query (M)
- DAX
- Excel source workbook
- Git for version control

---

## License & Attribution

Educational / portfolio project based on a student FP&A–GL dataset. Adapt freely for interview demos; replace the sample workbook with your own data for production use.
