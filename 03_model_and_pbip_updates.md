# 03 — Model & PBIP Updates

## Single-source strategy

| Choice | Decision |
|---|---|
| Excel objects | **Sheets only** (`GL`, `Chart of Accounts`, `Calendar`, `Territory`, `CashFlow_St`, `SoCE_St`) |
| Named `tbl_*` tables | **Do not load** — avoids duplicate facts/dims |
| Auto date/time tables | **Disabled / removed** — use `Calendar` as the only date table |

Source workbook: `Data file for students.xlsx`

---

## Star schema (implemented in TMDL)

```
                    Calendar[Date]
                         ↑ 1
                         │ *
                        GL
                    * /     \ *
                     /       \
 Chart of Accounts[Account_key]   Territory[Territory_key]
              1                         1
```

| Relationship | From (many) | To (one) | Filter |
|---|---|---|---|
| `Rel_GL_Calendar` | `GL[Date]` | `Calendar[Date]` | Single |
| `Rel_GL_ChartOfAccounts` | `GL[Account_key]` | `Chart of Accounts[Account_key]` | Single |
| `Rel_GL_Territory` | `GL[Territory_key]` | `Territory[Territory_key]` | Single |

### CashFlow_St & SoCE_St pattern

**No active (or inactive) relationships** to `GL` / `Chart of Accounts`.

Why: both mapping tables contain many rows per `Account_key` with different `ValueType` / `Balancetype`, which creates ambiguous many-to-many filter paths if related.

**Pattern used:** disconnected mapping tables + `TREATAS` in measures:

- `[Cash Flow Amount]` switches on `CashFlow_St[ValueType]`
- `[SoCE Amount]` switches on `SoCE_St[Balancetype]`

`PnL Bridge` is also disconnected (waterfall categories only).

---

## Sign convention (do not flip in M)

| Item | Sign in `GL[Amount]` |
|---|---|
| Sales / income | Positive |
| COGS, OPEX, D&A, Interest & Tax, Adjusting | Negative |
| Assets | + increase / − decrease |
| Liabilities & Equity | + increase / − decrease |

Integrity anchors (full model):

- ΔAssets = ΔL+E = **12,320,001** → `[Reconciliation Check]` ≈ 0 when both sides filtered to BS movements in period (full history: Assets − L&E ≈ 0)
- P&L Net = −Adjusting = RE(200) = **3,216,948**
- Grand total Amount ≠ 0 (expected for signed natural-balance GL)

### Adjusting treatment

- Keep CoA row `Account_key = 1010`, `Report = Adjusting`, `IsAdjusting = TRUE`
- Exclude from P&L KPIs via `Report = "Profit and Loss"`
- Purpose: closes net income into Retained Earnings

---

## Calendar as Date table

Already set in TMDL: `dataCategory: Time`, `Date` `isKey`.

In Desktop after open:

1. Right-click `Calendar` → **Mark as date table** → `Date`
2. Confirm Sort by Column:
   - `Month` → `MonthNumber`
   - `Day` → `DayNumber`
   - `MonthYear` → `MonthYearSort`
   - `Quarter` / `QuarterLabel` → `QuarterNumber`
3. CoA: `Class`→`ClassSort`, `SubClass`→`SubClassSort`, `SubClass2`→`SubClass2Sort`, `Account`/`SubAccount`→`AccountSort`

---

## ValueType / Balancetype reference

### CashFlow_St[ValueType]

| Value | Measure behavior |
|---|---|
| `Opening_balance` | Cumulative before `MIN(Calendar[Date])` |
| `Closing_balance` | Cumulative through `MAX(Calendar[Date])` |
| `All_FTP`, `All_FTP_CS` | All period movements |
| `All_FTP_Positive`, `All_FTP_Positive_CS` | Period `Amount > 0` |
| `All_FTP_Negative`, `All_FTP_Negative_CS` | Period `Amount < 0` × SignRule −1 |

### SoCE_St[Balancetype]

| Value | Measure behavior |
|---|---|
| `Opening_balance` / `Closing_balance` | Point-in-time balances |
| `TBDL`, `FTP` | Period movements |
| `FTP_positive` / `FTP_negative` | Polarity filters |

---

## PBIP file map

| Path | Role |
|---|---|
| `Enterprise_FPA_Financial_Analytics.pbip` | Entry point |
| `...SemanticModel/definition/model.tmdl` | Table refs |
| `...SemanticModel/definition/relationships.tmdl` | 3 star relationships |
| `...SemanticModel/definition/tables/*.tmdl` | 8 tables including `_Measures`, `PnL_Bridge` (M import only) |
| `...Report/definition/pages/` | 4 scaffolded pages |

---

## Desktop checklist after open

1. Refresh all queries (Excel credentials / privacy level = Organizational or ignore levels as needed).
2. Confirm **no** `tbl_*` or LocalDateTable objects remain.
3. Model view: exactly **3** relationships; CF/SoCE/PnL Bridge disconnected.
4. Smoke-test: `[Revenue]` ≈ 17,108,642; `[Net Profit]` ≈ 3,216,948; `[Total Assets]` = `[Liabilities And Equity]` ≈ 12,320,001.
5. Bind visuals per `04_visual_build_guide.md` (pages are intentionally empty scaffolds).

## Fix log (open-error / blank canvas)

| Issue | Fix |
|---|---|
| DAX measure names with `&` (`Interest & Tax`, `D&A`, `Cash & Cash Equivalents`) break bracket refs (`[A & B]` parses as concatenate) | Renamed to `Interest and Tax`, `DA`, `Cash and Cash Equivalents`; pct measures use `Pct` suffix |
| Malformed / over-indented M in TMDL partitions | Rewrote all import partitions with validated M |
| Root-level `annotation PBI_ResultType` colliding across tables | Scoped annotations under each table |
| Boolean `formatString` with unescaped quotes | Removed boolean formatString |
| Hand-authored visuals risk PBIR schema breakage | Kept empty valid page JSON; use `04_visual_build_guide.md` |
| Stale `cache.abf` | Deleted under `.SemanticModel/.pbi/` |
| Desktop error: cannot change `_Measures` partition Calculated→M | **Deleted** `_Measures` / `PnL Bridge`; created new **`_Measures`** and **`PnL_Bridge`** as M-import tables with new lineage IDs |
