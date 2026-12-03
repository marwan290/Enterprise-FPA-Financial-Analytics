// =============================================================================
// 01_power_query_cleaning.m
// Enterprise FP&A & General Ledger Analytics — Power Query (M)
// Single source strategy: Excel SHEETS (not tbl_* named tables) to avoid
// duplicate loads and to explicitly drop GL junk columns Unnamed: 6–11.
// Workbook: Data file for students.xlsx
//
// HOW TO USE
// 1. Power BI Desktop > Transform data
// 2. For each QUERY section: Blank Query > Advanced Editor > paste that
//    section only (let … in). Rename exactly as indicated.
// 3. Disable load on GL_Integrity_Check after verification.
// 4. Close & Apply, then apply model steps in 03_model_and_pbip_updates.md
//
// SIGN CONVENTION (verified)
// Amount is signed natural-balance: Revenue +; Expenses/COGS/D&A/Interest&Tax/
// Adjusting −; Assets +/−; Liabilities & Equity +/−.
// ΔAssets = ΔLiabilities + ΔEquity = 12,320,001
// P&L Net = −Adjusting = RE(200) = 3,216,948
// Classic journal net-to-zero does NOT hold (by design).
// =============================================================================


// #############################################################################
// QUERY: GL
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    GL_Sheet = Source{[Item="GL", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(GL_Sheet, [PromoteAllScalars=true]),
    #"Removed Junk Columns" = Table.SelectColumns(#"Promoted Headers", {"EntryNo", "Date", "Territory_key", "Account_key", "Details", "Amount"}),
    #"Trimmed Details" = Table.TransformColumns(#"Removed Junk Columns", {{"Details", each Text.Trim(Text.Clean(_)), type text}}),
    #"Filtered Valid Rows" = Table.SelectRows(#"Trimmed Details", each [EntryNo] <> null and [Date] <> null and [Territory_key] <> null and [Account_key] <> null and [Amount] <> null),
    #"Changed Types" = Table.TransformColumnTypes(#"Filtered Valid Rows", {
        {"EntryNo", type number}, {"Date", type date}, {"Territory_key", Int64.Type},
        {"Account_key", Int64.Type}, {"Details", type text}, {"Amount", Currency.Type}
    }),
    #"Added EntryGroup" = Table.AddColumn(#"Changed Types", "EntryGroup", each Int64.From(Number.RoundDown([EntryNo], 0)), Int64.Type),
    #"Added EntryLeg" = Table.AddColumn(#"Added EntryGroup", "EntryLeg", each Int64.From(Number.Round(Number.Mod([EntryNo], 1) * 10, 0)), Int64.Type),
    #"Added JournalKey" = Table.AddColumn(#"Added EntryLeg", "JournalKey", each Text.Combine({Text.From([Territory_key]), Date.ToText([Date], "yyyy-MM-dd"), Text.From([EntryGroup])}, "|"), type text),
    Final = Table.ReorderColumns(#"Added JournalKey", {"EntryNo", "EntryGroup", "EntryLeg", "JournalKey", "Date", "Territory_key", "Account_key", "Details", "Amount"})
in
    Final


// #############################################################################
// QUERY: Chart of Accounts
// Adjusting (Account_key 1010): KEEP row. IsAdjusting=true. Exclude from P&L
// measures via Report = "Profit and Loss". It closes P&L into Retained Earnings.
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    CoA_Sheet = Source{[Item="Chart of Accounts", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(CoA_Sheet, [PromoteAllScalars=true]),
    #"Selected Columns" = Table.SelectColumns(#"Promoted Headers", {"Account_key", "Report", "Class", "SubClass", "SubClass2", "Account", "SubAccount"}),
    #"Trimmed Text" = Table.TransformColumns(#"Selected Columns", {
        {"Report", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Class", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"SubClass", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"SubClass2", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Account", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"SubAccount", each if _ = null then null else Text.Trim(Text.Clean(_)), type text}
    }),
    #"Changed Types" = Table.TransformColumnTypes(#"Trimmed Text", {
        {"Account_key", Int64.Type}, {"Report", type text}, {"Class", type text},
        {"SubClass", type text}, {"SubClass2", type text}, {"Account", type text}, {"SubAccount", type text}
    }),
    #"Added IsAdjusting" = Table.AddColumn(#"Changed Types", "IsAdjusting", each [Report] = "Adjusting" or [Account_key] = 1010, type logical),
    #"Added Statement" = Table.AddColumn(#"Added IsAdjusting", "Statement", each
        if [Report] = "Balance Sheet" then "Balance Sheet"
        else if [Report] = "Profit and Loss" then "Income Statement"
        else if [Report] = "Adjusting" then "Adjusting" else "Other", type text),
    #"Added ReportSort" = Table.AddColumn(#"Added Statement", "ReportSort", each
        if [Report] = "Balance Sheet" then 1 else if [Report] = "Profit and Loss" then 2 else if [Report] = "Adjusting" then 9 else 99, Int64.Type),
    #"Added ClassSort" = Table.AddColumn(#"Added ReportSort", "ClassSort", each
        if [Class] = "Assets" then 10 else if [Class] = "Liabilities and Owners Equity" then 20
        else if [Class] = "Trading account" then 30 else if [Class] = "Operating account" then 40
        else if [Class] = "Non-operating" then 50 else if [Class] = "Interest & Tax" then 60
        else if [Class] = "Adjusting" then 90 else 99, Int64.Type),
    #"Added SubClassSort" = Table.AddColumn(#"Added ClassSort", "SubClassSort", each
        if [SubClass] = "Assets" then 10 else if [SubClass] = "Liabilities" then 20
        else if [SubClass] = "Owners Equity" then 30 else if [SubClass] = "Sales" then 40
        else if [SubClass] = "Cost of Sales" then 50 else if [SubClass] = "Operating Expenses" then 60
        else if [SubClass] = "Depreciation & Amortization" then 70 else if [SubClass] = "Interest Income" then 80
        else if [SubClass] = "Gain/Loss on Sales of Asset" then 81 else if [SubClass] = "Exchange Loss/Gain" then 82
        else if [SubClass] = "Dividend Income" then 83 else if [SubClass] = "Interest Expense" then 90
        else if [SubClass] = "Taxation" then 91 else if [SubClass] = "Adjusting" then 99 else 50, Int64.Type),
    #"Added SubClass2Sort" = Table.AddColumn(#"Added SubClassSort", "SubClass2Sort", each
        if [SubClass2] = "Current Assets" then 10 else if [SubClass2] = "Non-Current Assets" then 20
        else if [SubClass2] = "Current Liabilities" then 30 else if [SubClass2] = "Long Term Liabilities" then 40
        else if [SubClass2] = "Share Capital" then 50 else if [SubClass2] = "Share Premium" then 51
        else if [SubClass2] = "Retained Earnings" then 52 else if [SubClass2] = "Sales" then 60
        else if [SubClass2] = "Cost of Sales" then 70 else if [SubClass2] = "Sales & Distribution" then 80
        else if [SubClass2] = "Marketing" then 81 else if [SubClass2] = "Administration" then 82
        else if [SubClass2] = "Depreciation" then 90 else if [SubClass2] = "Amortization" then 91
        else if [SubClass2] = "Interest Income" then 100 else if [SubClass2] = "Gain/Loss on Sales of Asset" then 101
        else if [SubClass2] = "Exchange Loss/Gain" then 102 else if [SubClass2] = "Dividend Income" then 103
        else if [SubClass2] = "Interest Expense" then 110 else if [SubClass2] = "Taxation" then 111
        else if [SubClass2] = "Adjusting" then 999 else 50, Int64.Type),
    #"Added AccountSort" = Table.AddColumn(#"Added SubClass2Sort", "AccountSort", each [Account_key], Int64.Type),
    #"Added SubAccountSort" = Table.AddColumn(#"Added AccountSort", "SubAccountSort", each [Account_key], Int64.Type),
    #"Added FS_SortOrder" = Table.AddColumn(#"Added SubAccountSort", "FS_SortOrder", each
        [ReportSort] * 1000000 + [ClassSort] * 10000 + [SubClass2Sort] * 100 + Number.Mod([Account_key], 100), Int64.Type),
    Final = Table.ReorderColumns(#"Added FS_SortOrder", {
        "Account_key", "Report", "Statement", "IsAdjusting", "Class", "SubClass", "SubClass2",
        "Account", "SubAccount", "ReportSort", "ClassSort", "SubClassSort", "SubClass2Sort",
        "AccountSort", "SubAccountSort", "FS_SortOrder"
    })
in
    Final


// #############################################################################
// QUERY: Calendar
// After load: Mark as Date Table on [Date].
// Sort By Column: Month→MonthNumber, Day→DayNumber, MonthYear→MonthYearSort,
// Quarter/QuarterLabel→QuarterNumber.
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    Calendar_Sheet = Source{[Item="Calendar", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(Calendar_Sheet, [PromoteAllScalars=true]),
    #"Selected Columns" = Table.SelectColumns(#"Promoted Headers", {"Date", "Year", "Quarter", "Month", "Day"}),
    #"Trimmed Text" = Table.TransformColumns(#"Selected Columns", {
        {"Quarter", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Month", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Day", each if _ = null then null else Text.Trim(Text.Clean(_)), type text}
    }),
    #"Changed Types" = Table.TransformColumnTypes(#"Trimmed Text", {
        {"Date", type date}, {"Year", Int64.Type}, {"Quarter", type text}, {"Month", type text}, {"Day", type text}
    }),
    #"Filtered Dates" = Table.SelectRows(#"Changed Types", each [Date] <> null),
    #"Removed Duplicates" = Table.Distinct(#"Filtered Dates", {"Date"}),
    #"Added MonthNumber" = Table.AddColumn(#"Removed Duplicates", "MonthNumber", each Date.Month([Date]), Int64.Type),
    #"Added QuarterNumber" = Table.AddColumn(#"Added MonthNumber", "QuarterNumber", each Date.QuarterOfYear([Date]), Int64.Type),
    #"Added DayNumber" = Table.AddColumn(#"Added QuarterNumber", "DayNumber", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
    #"Added MonthYear" = Table.AddColumn(#"Added DayNumber", "MonthYear", each Date.ToText([Date], "MMM yyyy"), type text),
    #"Added MonthYearSort" = Table.AddColumn(#"Added MonthYear", "MonthYearSort", each [Year] * 100 + [MonthNumber], Int64.Type),
    #"Added YearMonth" = Table.AddColumn(#"Added MonthYearSort", "YearMonth", each Date.StartOfMonth([Date]), type date),
    #"Added QuarterLabel" = Table.AddColumn(#"Added YearMonth", "QuarterLabel", each "Q" & Text.From([QuarterNumber]), type text),
    #"Reordered Columns" = Table.ReorderColumns(#"Added QuarterLabel", {
        "Date", "Year", "Quarter", "QuarterLabel", "QuarterNumber", "Month", "MonthNumber",
        "MonthYear", "MonthYearSort", "YearMonth", "Day", "DayNumber"
    }),
    Final = Table.Sort(#"Reordered Columns", {{"Date", Order.Ascending}})
in
    Final


// #############################################################################
// QUERY: Territory
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    Territory_Sheet = Source{[Item="Territory", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(Territory_Sheet, [PromoteAllScalars=true]),
    #"Selected Columns" = Table.SelectColumns(#"Promoted Headers", {"Territory_key", "Country", "Region"}),
    #"Trimmed Text" = Table.TransformColumns(#"Selected Columns", {
        {"Country", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Region", each if _ = null then null else Text.Trim(Text.Clean(_)), type text}
    }),
    #"Changed Types" = Table.TransformColumnTypes(#"Trimmed Text", {
        {"Territory_key", Int64.Type}, {"Country", type text}, {"Region", type text}
    }),
    #"Filtered Rows" = Table.SelectRows(#"Changed Types", each [Territory_key] <> null),
    #"Removed Duplicates" = Table.Distinct(#"Filtered Rows", {"Territory_key"}),
    #"Added TerritoryLabel" = Table.AddColumn(#"Removed Duplicates", "TerritoryLabel", each [Country] & " (" & [Region] & ")", type text),
    Final = Table.Sort(#"Added TerritoryLabel", {{"Territory_key", Order.Ascending}})
in
    Final


// #############################################################################
// QUERY: CashFlow_St
// ValueType handling (used by DAX TREATAS measures):
//   Opening_balance ........ cumulative before period start
//   Closing_balance ........ cumulative through period end
//   All_FTP / All_FTP_CS ... all period movements
//   All_FTP_Positive[_CS] .. period Amount > 0
//   All_FTP_Negative[_CS] .. period Amount < 0 (SignRule = -1)
// NO relationship to GL — prevents ambiguous M:M paths.
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    CF_Sheet = Source{[Item="CashFlow_St", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(CF_Sheet, [PromoteAllScalars=true]),
    #"Selected Columns" = Table.SelectColumns(#"Promoted Headers", {"Type", "Subtype", "Account", "SubAccount", "ValueType", "Account_key"}),
    #"Trimmed Text" = Table.TransformColumns(#"Selected Columns", {
        {"Type", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Subtype", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Account", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"SubAccount", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"ValueType", each if _ = null then null else Text.Trim(Text.Clean(_)), type text}
    }),
    #"Changed Types" = Table.TransformColumnTypes(#"Trimmed Text", {
        {"Type", type text}, {"Subtype", type text}, {"Account", type text},
        {"SubAccount", type text}, {"ValueType", type text}, {"Account_key", Int64.Type}
    }),
    #"Filtered Rows" = Table.SelectRows(#"Changed Types", each [Account_key] <> null and [ValueType] <> null),
    #"Added CF_Section" = Table.AddColumn(#"Filtered Rows", "CF_Section", each
        let t = Text.Lower([Type] ?? "") in
            if Text.Contains(t, "start of the year") then "Opening Cash"
            else if Text.Contains(t, "end of the year") then "Closing Cash"
            else if Text.Contains(t, "operating") then "Operating"
            else if Text.Contains(t, "investing") then "Investing"
            else if Text.Contains(t, "financing") then "Financing" else "Other", type text),
    #"Added CF_SectionSort" = Table.AddColumn(#"Added CF_Section", "CF_SectionSort", each
        if [CF_Section] = "Opening Cash" then 1 else if [CF_Section] = "Operating" then 2
        else if [CF_Section] = "Investing" then 3 else if [CF_Section] = "Financing" then 4
        else if [CF_Section] = "Closing Cash" then 5 else 9, Int64.Type),
    #"Added ValueLogic" = Table.AddColumn(#"Added CF_SectionSort", "ValueLogic", each
        let v = [ValueType] in
            if v = "Opening_balance" then "Opening Balance"
            else if v = "Closing_balance" then "Closing Balance"
            else if Text.Contains(v, "Positive") then "Period Movement (Positive only)"
            else if Text.Contains(v, "Negative") then "Period Movement (Negative only)"
            else if Text.Contains(v, "All_FTP") then "Period Movement (All)" else "Other", type text),
    #"Added SignRule" = Table.AddColumn(#"Added ValueLogic", "SignRule", each if Text.Contains([ValueType], "Negative") then -1 else 1, Int64.Type),
    #"Added IsCashScope" = Table.AddColumn(#"Added SignRule", "IsCashScope", each Text.Contains([ValueType], "_CS"), type logical),
    #"Added CF_MapKey" = Table.AddIndexColumn(#"Added IsCashScope", "CF_MapKey", 1, 1, Int64.Type),
    Final = Table.ReorderColumns(#"Added CF_MapKey", {
        "CF_MapKey", "CF_Section", "CF_SectionSort", "Type", "Subtype", "Account", "SubAccount",
        "ValueType", "ValueLogic", "SignRule", "IsCashScope", "Account_key"
    })
in
    Final


// #############################################################################
// QUERY: SoCE_St
// Balancetype handling:
//   Opening_balance / Closing_balance ... point-in-time balances
//   TBDL ................................ period movement (opening adj)
//   FTP ................................. all period movements
//   FTP_positive / FTP_negative ......... polarity filters (SignRule)
// NO relationship to GL — TREATAS in DAX.
// #############################################################################
let
    Source = Excel.Workbook(File.Contents("E:\Enterprise FP&A & General Ledger Analytics\Data file for students.xlsx"), null, true),
    SoCE_Sheet = Source{[Item="SoCE_St", Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(SoCE_Sheet, [PromoteAllScalars=true]),
    #"Selected Columns" = Table.SelectColumns(#"Promoted Headers", {"Type", "Account", "Balancetype", "Account_key"}),
    #"Trimmed Text" = Table.TransformColumns(#"Selected Columns", {
        {"Type", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Account", each if _ = null then null else Text.Trim(Text.Clean(_)), type text},
        {"Balancetype", each if _ = null then null else Text.Trim(Text.Clean(_)), type text}
    }),
    #"Changed Types" = Table.TransformColumnTypes(#"Trimmed Text", {
        {"Type", type text}, {"Account", type text}, {"Balancetype", type text}, {"Account_key", Int64.Type}
    }),
    #"Filtered Rows" = Table.SelectRows(#"Changed Types", each [Account_key] <> null and [Balancetype] <> null),
    #"Added BalanceLogic" = Table.AddColumn(#"Filtered Rows", "BalanceLogic", each
        let b = [Balancetype] in
            if b = "Opening_balance" then "Opening Balance"
            else if b = "Closing_balance" then "Closing Balance"
            else if b = "TBDL" then "Trial Balance / Opening Adj"
            else if b = "FTP" then "Period Movement (All)"
            else if b = "FTP_negative" then "Period Movement (Negative only)"
            else if b = "FTP_positive" then "Period Movement (Positive only)" else "Other", type text),
    #"Added SignRule" = Table.AddColumn(#"Added BalanceLogic", "SignRule", each if [Balancetype] = "FTP_negative" then -1 else 1, Int64.Type),
    #"Added SoCE_SectionSort" = Table.AddColumn(#"Added SignRule", "SoCE_SectionSort", each
        if [Type] = "Balance at the beginning" then 1 else if [Type] = "Changes in accounting policy" then 2
        else if [Type] = "Total income for the period" then 3 else if [Type] = "Dividends paid in the period" then 4
        else if [Type] = "Issue of share capital" then 5 else if [Type] = "Balance at the end" then 6 else 9, Int64.Type),
    #"Added SoCE_MapKey" = Table.AddIndexColumn(#"Added SoCE_SectionSort", "SoCE_MapKey", 1, 1, Int64.Type),
    Final = Table.ReorderColumns(#"Added SoCE_MapKey", {
        "SoCE_MapKey", "Type", "SoCE_SectionSort", "Account", "Balancetype", "BalanceLogic", "SignRule", "Account_key"
    })
in
    Final


// #############################################################################
// QUERY: GL_Integrity_Check  (DISABLE LOAD after Pass=TRUE)
// Checks: row count, ΔAssets=ΔL+E, P&L=−Adjusting=RE200, orphan Account_keys
// #############################################################################
let
    GL = GL,
    CoA = #"Chart of Accounts",
    Joined = Table.NestedJoin(GL, {"Account_key"}, CoA, {"Account_key"}, "CoA", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Joined, "CoA", {"Report", "Class", "IsAdjusting"}, {"Report", "Class", "IsAdjusting"}),
    AssetsSum = List.Sum(Table.SelectRows(Expanded, each [Class] = "Assets")[Amount]),
    LESum = List.Sum(Table.SelectRows(Expanded, each [Class] = "Liabilities and Owners Equity")[Amount]),
    PnL = List.Sum(Table.SelectRows(Expanded, each [Report] = "Profit and Loss")[Amount]),
    Adj = List.Sum(Table.SelectRows(Expanded, each [Report] = "Adjusting")[Amount]),
    RE = List.Sum(Table.SelectRows(Expanded, each [Account_key] = 200)[Amount]),
    Orphans = Table.RowCount(Table.SelectRows(Expanded, each [Report] = null)),
    Final = #table({"Check", "Value", "Expected", "Pass"}, {
        {"Row Count", Text.From(Table.RowCount(Expanded)), "27909", Table.RowCount(Expanded) = 27909},
        {"ΔAssets = ΔL+E", Text.Format("#{0} vs #{1}", {AssetsSum, LESum}), "Equal", Number.Round(AssetsSum, 2) = Number.Round(LESum, 2)},
        {"P&L = -Adjusting = RE200", Text.From(PnL), "3216948", Number.Round(PnL, 2) = Number.Round(-Adj, 2) and Number.Round(PnL, 2) = Number.Round(RE, 2)},
        {"Orphan Account_key", Text.From(Orphans), "0", Orphans = 0},
        {"Grand Total Amount ≠ 0", Text.From(List.Sum(Expanded[Amount])), "Signed natural-balance (not classic DR=CR)", List.Sum(Expanded[Amount]) <> 0}
    })
in
    Final


// #############################################################################
// QUERY: _Measures  (host table for DAX; hide column after load)
// #############################################################################
let
    Source = #table({"_"}, {{null}}),
    Final = Table.TransformColumnTypes(Source, {{"_", type text}})
in
    Final
