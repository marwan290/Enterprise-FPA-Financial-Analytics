# 05 — Charts Canvas Binding Guide (Updated)

**PBIP:** `Enterprise_FPA_Financial_Analytics.pbip` · Canvas **1280×720** · Measures on **`_Measures`**  
**Theme:** Navy `#0B1F33` · Accent `#1F4E79` · Teal `#0E7C7B` · Sky `#4A90A4` · Crimson `#B42318` · Amber `#C47B0A` · Canvas `#F5F7FA`

PBIR visuals are authored under each page’s `visuals/` folder. Use this guide to repair or polish in Desktop if anything is dropped.

---

## Layout rules applied

| Rule | Implementation |
|---|---|
| No slicer/title overlap | Banner **0–44**; all slicers start at **y=52**, height **56** |
| No KPI clipping | KPI value **20pt**, display units **Millions** (or None for %), card height **88–100** |
| No blank YoY strips | Exec KPIs use **New card (`cardVisual`)** with **Reference label = YoY %** in the same tile |
| No Assets+L&E donut total | Replaced with **clustered column**: `[Total Assets]` vs `[Liabilities And Equity]` (sides stay separate) |
| CF not only Closing | `Cash Flow Amount` aggregates via **SUMX** over `CF_MapKey`; matrix shows Opening → Op/Inv/Fin → Closing |

**Synced slicers:** `Calendar[Year]` = SyncYear · `Territory[Region]` = SyncRegion (all pages).

---

## Page 1 — Executive Summary

| Visual | Wells | Notes |
|---|---|---|
| Slicers | `Calendar[Year]`, `Territory[Region]`, `Territory[Country]` | Below banner |
| KPI cards (×4) | Data: `[Revenue]` / `[Gross Profit]` / `[Net Profit]` / `[Cash Balance]` · Reference: matching `* YoY Pct` | Millions + YoY % |
| Line | X `Calendar[MonthYear]` · Y `[Revenue]`, `[Net Profit]` | |
| Clustered bar | Y `Territory[Country]` · X `[Revenue]` | Sort DESC |
| Clustered bar | Y `Chart of Accounts[SubAccount]` · X `[Expense Abs by Account]` | `filterConfig` type **`VisualTopN`** · `Condition.VisualTopN.ItemCount` = **8** (not `TopN`) |
| Line | X `MonthYear` · Y `[Gross Margin Pct]`, `[Net Margin Pct]` | Axis = % (not millions) |
| Table | Region, Country, Revenue, Net Margin % | |

**Desktop polish:** conditional font on YoY reference (green ≥0 / crimson &lt;0).

---

## Page 2 — Income Statement

**Page filter:** `Chart of Accounts[Report]` = `Profit and Loss`.

| Visual | Wells |
|---|---|
| Slicers | Year, `QuarterLabel`, Region |
| Cards | `[Gross Margin Pct]`, `[Operating Margin Pct]`, `[Net Margin Pct]` |
| Matrix | Rows: Class → SubClass → Account → SubAccount · Values: Actuals, PY Amount, YoY Variance, Pct of Revenue |
| Waterfall | Category `PnL_Bridge[Step]` · Y `[PnL Bridge Amount]` · interaction → matrix = **None** |
| Line | MonthYear · Gross / Operating / Net Margin % |

**Sign convention:** signed natural balance (expenses negative). Totals: Revenue, COGS, Gross Profit, Operating Profit (EBIT), Net Profit via bridge steps.

---

## Page 3 — Balance Sheet & Cash Flow

| Visual | Wells | Logic |
|---|---|---|
| Cards | Total Assets · **Liabilities & Equity** · Liabilities · Equity · Cash · WC · **Assets − L&E** | Assets and L&E never summed into one total |
| Matrix | Class → SubClass2 → Account → SubAccount · `[BS Cumulative Balance]` | Visual filter Report = Balance Sheet |
| Column | `[Total Assets]`, `[Liabilities And Equity]` | Side-by-side balance check |
| Column | Current / Non-Current Assets · Current / LT Liabilities | Liquidity & capital structure |
| Column | Operating / Investing / Financing / **Net Cash Flow** | Period movements |
| Matrix | `CashFlow_St` Section → Type → Subtype · `[Cash Flow Amount]` | Full statement |
| Matrix | `SoCE_St` Type → Account · `[SoCE Amount]` | |

---

## Page 4 — GL Audit

| Visual | Wells |
|---|---|
| Slicers | Year, Month, Region, Country, Class, Account, **Details** |
| Cards | Transaction Count, Journal Count, Debit Amount, Credit Amount, Total Amount (net ≈ 0) |
| Table | Entry #, Journal, Date, Region, Country, Class, Account, Sub-Account, Details, Amount |

**Desktop:** add **Back** button + drill-through field `Chart of Accounts[SubAccount]` if desired. Placeholder text removed.

---

## Desktop checklist before Ctrl+S

1. Close Desktop fully → open `Enterprise_FPA_Financial_Analytics.pbip`.
2. **Home → Refresh** (8 tables; measures under `_Measures`).
3. Exec: KPI values show as **M** without clipping; YoY sits inside each card; territory/expense bars readable.
4. P&L: matrix + bridge + margin trend fill the page; no huge empty pane.
5. BS: Assets card ≈ L&E card (~12.32M); **Assets − L&E ≈ 0**; column chart does **not** show ~24.64M center total.
6. CF: matrix expands Opening / Operating / Investing / Financing / Closing (not only Closing Cash).
7. GL Audit: no “Add Back button…” text; table headers clean; Debits/Credits/Net cards visible.
8. Optional: Mark `Calendar` as date table · Sync slicers · YoY conditional colors · Top N already authored.
9. **Ctrl+S**.
