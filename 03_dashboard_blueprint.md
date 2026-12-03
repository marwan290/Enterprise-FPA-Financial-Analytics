# 03 — Executive Dashboard Blueprint

**Report:** Enterprise FP&A & General Ledger Analytics  
**Canvas:** 16:9 — **1280 × 720**  
**Pages:** Executive Summary · Income Statement · Balance Sheet & Cash Flow · GL Audit  

Scaffolded page folders already exist under `Enterprise_FPA_Financial_Analytics.Report/definition/pages/`. Bind visuals in Power BI Desktop using this guide.

---

## 0. Theme

### Palette

| Token | Hex | Use |
|---|---|---|
| navy | `#0B1F33` | Title bar, primary text |
| accent | `#1F4E79` | Primary series, headers |
| teal | `#0E7C7B` | Revenue / Assets / favorable |
| sky | `#4A90A4` | Net Profit series |
| crimson | `#B42318` | Expenses / unfavorable YoY |
| green | `#2E7D32` | Favorable YoY |
| amber | `#C47B0A` | Liabilities / WC accent |
| canvas | `#F5F7FA` | Page background |
| panel | `#FFFFFF` | Visual backgrounds |
| rule | `#D7DEE7` | Borders / gridlines |
| muted | `#5B6B7C` | Labels |

### Typography

| Element | Font | Size | Color |
|---|---|---|---|
| Page title | Segoe UI Semibold | 20 | `#FFFFFF` on navy bar |
| Section header | Segoe UI Semibold | 12 | `#1F4E79` |
| KPI value | Segoe UI Semibold | 28 | `#0B1F33` |
| KPI label | Segoe UI | 10 | `#5B6B7C` |
| Axis / matrix | Segoe UI | 9 | `#3D4F61` |

### Number formats

| Type | Format string |
|---|---|
| Currency | `#,##0.00;(#,##0.00);—` |
| Percent | `0.0%;(0.0%);—` |
| Count | `#,##0` |

### Global chrome (every page)

- Rectangle title bar: `(0,0)` 1280×48 fill `#0B1F33`
- Title text (white 20 pt) at `(16,10)`
- Synced slicers: `Calendar[Year]`, `Territory[Region]`

### Cross-filtering

- Slicers filter all visuals on page.
- Trend/region charts cross-highlight KPIs and tables.
- Waterfall does **not** filter P&L matrix (Edit interactions → None).
- Page 4 is drill-through target from P&L / expense visuals.

---

## Page 1 — Executive Summary (`page_exec_summary`)

| ID | Visual | X,Y | W×H | Binding |
|---|---|---|---|---|
| S1 | Dropdown slicer | 900,8 | 140×32 | `Calendar[Year]` |
| S2 | Dropdown slicer | 16,56 | 180×32 | `Territory[Region]` |
| S3 | Dropdown slicer | 204,56 | 180×32 | `Territory[Country]` |
| K1 | Card / New card | 16,96 | 300×100 | `[Revenue]` + ref `[Revenue YoY %]` |
| K2 | Card | 328,96 | 300×100 | `[Gross Profit]` + `[Gross Profit YoY %]` |
| K3 | Card | 640,96 | 300×100 | `[Net Profit]` + `[Net Profit YoY %]` |
| K4 | Card | 952,96 | 312×100 | `[Cash Balance]` + `[Cash Balance YoY %]` |
| C1 | Line chart | 16,210 | 820×190 | X=`Calendar[MonthYear]`; Y=`[Revenue]`,`[Net Profit]` |
| C2 | Clustered bar | 852,210 | 412×190 | Axis=`Territory[Country]`; Values=`[Revenue]` DESC |
| C3 | Clustered bar | 16,420 | 620×260 | Axis=`Chart of Accounts[SubAccount]`; Values=`[Expense Abs by Account]`; Top N 8 |
| T1 | Table | 652,420 | 612×260 | Region, Country, Revenue, Gross Profit, Net Profit, Net Margin %, Cash Balance |

Conditional formatting: YoY % green `#2E7D32` if ≥0 else crimson `#B42318`.

---

## Page 2 — Income Statement (`page_income_stmt`)

**Page filter:** `Chart of Accounts[Report]` is `Profit and Loss`.

| ID | Visual | X,Y | W×H | Binding |
|---|---|---|---|---|
| S1–S3 | Slicers | 16/164/292,56 | — | Year, QuarterLabel, Region |
| M1 | **Matrix** | 16,100 | 780×580 | Rows: `Class`→`SubClass`→`Account`→`SubAccount`; Values: `[Actuals]`, `[PY Amount]` (rename PY), `[YoY Variance]`, `[Pct of Revenue]` |
| W1 | **Waterfall** | 812,100 | 452×580 | Category=`PnL Bridge[Step]`; Y=`[PnL Bridge Amount]`; Increase `#0E7C7B`, Decrease `#B42318`, Total `#1F4E79` |

Drill-through: from matrix `SubAccount` → **GL Audit**.

---

## Page 3 — Balance Sheet & Cash Flow (`page_bs_cf`)

BS measures are **point-in-time** (cumulative through `MAX(Calendar[Date])`).

| ID | Visual | X,Y | W×H | Binding |
|---|---|---|---|---|
| S1–S3 | Slicers | top | — | Year, Month, Region |
| K1–K5 | Cards | 16–1024,100 | 240×90 | `[Total Assets]`, `[Total Liabilities]`, `[Total Equity]`, `[Cash Balance]`, `[Working Capital]` |
| M1 | Matrix | 16,210 | 780×240 | Filter Report=`Balance Sheet`; Rows Class→SubClass2→Account→SubAccount; Values `[BS Cumulative Balance]` |
| D1 | Donut | 812,210 | 452×240 | Legend=`Class` (BS); Values=`[BS Cumulative Balance]` |
| M2 | Matrix | 16,470 | 780×220 | Rows=`CashFlow_St[CF_Section]`→`Type`→`Subtype`; Values=`[Cash Flow Amount]` |
| M3 | Matrix | 812,470 | 452×220 | Rows=`SoCE_St[Type]`→`Account`; Values=`[SoCE Amount]` |

Optional: card `[Operating Cash Flow]`.

---

## Page 4 — GL Audit (`page_gl_audit`)

| ID | Visual | Binding |
|---|---|---|
| Drill-through well | Add `Chart of Accounts[SubAccount]` (+ optional Year, Country) |
| Back button | Action = Back at (16,56) |
| Slicers | Year, Month, Region, Country, Class, Account; optional `GL[Amount]` range |
| KPI strip | `[Transaction Count]`, `[Journal Count]`, `[Debit Amount]`, `[Credit Amount]`, `[Total Amount]` |
| Table | Columns in order: `GL[EntryNo]`, `JournalKey`, `Date`, `Territory[Country]`, `Region`, `Chart of Accounts[Account]`, `SubAccount`, `Class`, `GL[Details]`, `GL[Amount]` |
| Sort | Date ASC, then EntryNo ASC |
| CF Amount | Negative = crimson font; positive = teal |

---

## Build sequence

1. Open `Enterprise_FPA_Financial_Analytics.pbip` → Refresh.
2. Verify model per `03_model_and_pbip_updates.md`.
3. Apply theme colors (§0).
4. Bind Page 1 → 2 → 3 → 4.
5. Sync Year + Region slicers across pages.
6. Configure drill-through on GL Audit; test from P&L Salaries/Commissions.
7. Validate KPIs vs anchors in `03_model_and_pbip_updates.md`.
