# 04 — Exact Visual-by-Visual Build Guide (Power BI Desktop)

**Why this file exists:** Quick visual checklist after Refresh. **Authoritative canvas binding + what was written into `.Report`:** see `05_charts_canvas_guide.md`. PBIR visuals are now populated on all four pages; use this file / `05` to repair or polish if Desktop drops any visual.

**Pages (1280×720):** Executive Summary · Income Statement · Balance Sheet & Cash Flow · GL Audit  

**Theme:** Page bg `#F5F7FA` · Title bar `#0B1F33` · Accent `#1F4E79` · Teal `#0E7C7B` · Crimson `#B42318` · Green `#2E7D32`

**Measure name note (DAX-safe):** use `Gross Margin Pct`, `Net Margin Pct`, `DA`, `Interest and Tax`, `Cash and Cash Equivalents` / `Cash Balance`, `YoY Growth Pct`, `MoM Pct`, `Revenue YoY Pct`, `Net Profit YoY Pct`, `Cash Balance YoY Pct` (no `&` in measure names).

---

## Step 0 — Clear the two Desktop banners (do this first)

Banners like *“tables have incomplete or no data”* appear because PBIP opens with **empty import caches** until you refresh. All tables (including `_Measures` and `PnL_Bridge`) use **M import** partitions — one Refresh loads everything.

**Important:** Measure host table is **`_Measures`** (leading underscore, M import). Never name a table `Measures` — it is reserved and triggers `ModelSchemaValidationFailed`.

1. **Fully close** Power BI Desktop (not just the file).
2. Open `Enterprise_FPA_Financial_Analytics.pbip`.
3. If Excel credential prompt appears → OK. Privacy: **Organizational** (or ignore privacy levels).
4. **Home → Refresh** (wait for all queries).
5. Confirm Data pane: `GL` ~27,909 rows; measures under **`_Measures`**; waterfall dim **`PnL_Bridge`**.
6. **File → Save**.
7. Pages stay blank until you add visuals below (expected).

**If Refresh fails:** Transform data → parameter `pDataFilePath` =  
`E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx`.

---

## Before you build visuals

1. Model view: exactly **3** relationships (`GL`→`Calendar`, `Chart of Accounts`, `Territory`). No links from `CashFlow_St`, `SoCE_St`, or `PnL_Bridge`.
2. Right-click `Calendar` → **Mark as date table** → `Date` (if not already).
3. Smoke cards: `[Revenue]`, `[Net Profit]`, `[Cash Balance]`, `[Total Assets]`.

---

## Page 1 — Executive Summary

| # | Visual type | Position hint | Fields / binding | Format |
|---|---|---|---|---|
| 1 | Slicer (Dropdown) | Top-right | Field: `Calendar[Year]` | Sync across pages |
| 2 | Slicer (Dropdown) | Under title left | `Territory[Region]` | Sync |
| 3 | Slicer (Dropdown) | Next to Region | `Territory[Country]` | |
| 4 | Card / New card | KPI row 1 | Value: `[Revenue]`; reference label: `[Revenue YoY Pct]` | `#,##0`; pct `0.0%` green/red |
| 5 | Card | KPI row 2 | `[Gross Profit]` + `[Gross Profit YoY Pct]` | same |
| 6 | Card | KPI row 3 | `[Net Profit]` + `[Net Profit YoY Pct]` | same |
| 7 | Card | KPI row 4 | `[Cash Balance]` + `[Cash Balance YoY Pct]` | same |
| 8 | **Line chart** | Mid-left | X-axis: `Calendar[MonthYear]`; Y-axis values: `[Revenue]`, `[Net Profit]`; Legend on | Teal / Sky lines; title “Revenue & Net Profit by Month” |
| 9 | **Clustered bar** | Mid-right | Axis: `Territory[Country]`; Values: `[Revenue]`; sort by Revenue DESC | Title “Revenue by Territory” |
| 10 | **Clustered bar** | Bottom-left | Axis: `Chart of Accounts[SubAccount]`; Values: `[Expense Abs by Account]`; Filters pane → Top N = 8 by that measure | Color crimson; title “Top Expense Drivers” |
| 11 | **Table** | Bottom-right | Columns: `Territory[Region]`, `Country`, `[Revenue]`, `[Gross Profit]`, `[Net Profit]`, `[Net Margin Pct]`, `[Cash Balance]` | Totals on; sort Revenue DESC |

**Tooltips (charts):** add `[Revenue YoY Pct]`, `[Net Profit YoY Pct]`, `[Selected Period Label]`.

---

## Page 2 — Income Statement

**Page filter:** `Chart of Accounts[Report]` is `Profit and Loss`.

| # | Visual type | Binding | Format |
|---|---|---|---|
| 1–3 | Slicers | `Calendar[Year]`, `Calendar[QuarterLabel]`, `Territory[Region]` | Dropdown |
| 4 | **Matrix** | **Rows (in order):** `Chart of Accounts[Class]` → `[SubClass]` → `[Account]` → `[SubAccount]` · **Values:** `[Actuals]`, `[PY Amount]`, `[YoY Variance]`, `[Pct of Revenue]` | Rename headers: Actual / PY / YoY $ / % Rev · Formats `#,##0` and `0.0%` · YoY conditional green/red · Expand to SubClass by default |
| 5 | **Waterfall** | Category: `PnL_Bridge[Step]` · Y-axis: `[PnL Bridge Amount]` | Increase `#0E7C7B`, Decrease `#B42318`, Total `#1F4E79` · Title “Revenue to Net Profit” |

**Drill-through:** On **GL Audit** page, add `Chart of Accounts[SubAccount]` to Drill-through filters. From this matrix, right-click a SubAccount → Drill through → GL Audit.

**Edit interactions:** Waterfall → Matrix = **None**.

---

## Page 3 — Balance Sheet & Cash Flow

BS measures are point-in-time (cumulative through max visible date).

| # | Visual type | Binding | Format |
|---|---|---|---|
| 1–3 | Slicers | `Calendar[Year]`, `Calendar[Month]`, `Territory[Region]` | |
| 4 | Card | `[Total Assets]` | Accent teal |
| 5 | Card | `[Total Liabilities]` | Amber |
| 6 | Card | `[Total Equity]` | Navy |
| 7 | Card | `[Cash Balance]` | Sky |
| 8 | Card | `[Working Capital]` | Slate |
| 9 | **Matrix** | Visual filter: `Report` = `Balance Sheet` · Rows: `Class` → `SubClass2` → `Account` → `SubAccount` · Values: `[BS Cumulative Balance]` | `#,##0` · Title “Balance Sheet (Cumulative)” |
| 10 | **Donut** | Legend: `Chart of Accounts[Class]` (BS filter) · Values: `[BS Cumulative Balance]` | Assets vs L&E |
| 11 | **Matrix** | Rows: `CashFlow_St[CF_Section]` → `[Type]` → `[Subtype]` · Values: `[Cash Flow Amount]` | Title “Cash Flow Statement” |
| 12 | **Matrix** | Rows: `SoCE_St[Type]` → `[Account]` · Values: `[SoCE Amount]` | Title “Statement of Changes in Equity” |
| 13 | Card (optional) | `[Operating Cash Flow]` | Period OCF |

---

## Page 4 — GL Audit

| # | Visual type | Binding |
|---|---|---|
| 0 | Drill-through well | `Chart of Accounts[SubAccount]` (optional also Year, Country) |
| 1 | Button | Action = **Back** |
| 2–7 | Slicers | `Calendar[Year]`, `Calendar[Month]`, `Territory[Region]`, `Territory[Country]`, `Chart of Accounts[Class]`, `Chart of Accounts[Account]` |
| 8 | Optional | Numeric range slicer on `GL[Amount]` |
| 9–13 | Cards | `[Transaction Count]`, `[Journal Count]`, `[Debit Amount]`, `[Credit Amount]`, `[Total Amount]` |
| 14 | **Table** | Columns in order: `GL[EntryNo]`, `GL[JournalKey]`, `GL[Date]`, `Territory[Country]`, `Territory[Region]`, `Chart of Accounts[Account]`, `Chart of Accounts[SubAccount]`, `Chart of Accounts[Class]`, `GL[Details]`, `GL[Amount]` |
| Sort | | `Date` ASC, then `EntryNo` ASC |
| CF Amount | | Font color: <0 crimson, >0 teal |

---

## Sync slicers

View → Sync slicers: keep `Calendar[Year]` and `Territory[Region]` visible + synced on all 4 pages.

---

## 60-second validation after binding

| Check | Expect |
|---|---|
| No filter | Revenue ≈ 17,108,642 · Net Profit ≈ 3,216,948 · Cash ≈ 4,510,732 |
| Assets vs L&E cards | Both ≈ 12,320,001 |
| Month axis | Chronological (not alpha) |
| P&L Class order | Trading → Operating → Non-operating → Interest & Tax |
| CF Opening vs activity | Different logic / values |
| Drill from Salaries | GL Audit shows filtered lines only |
