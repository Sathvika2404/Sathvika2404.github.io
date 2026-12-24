---
slug: financial-performance
order: 2
status: review
title: "Financial Performance Analytics"
domain: "Public finance · FP&A"
tools: ["SQL", "DuckDB", "Excel 2019", "Power Query", "PivotTables", "Power BI", "DAX", "Python"]
repo: "https://github.com/Sathvika2404/financial-performance-analytics"
thumbnail: "static/img/projects/financial/01_executive_overview.jpg"
question: "San Francisco's General Fund: where do actual results drift from the adopted budget, and is the drift predictable?"
headline_finding: "Spending ran over budget in 7 of 8 years. Overtime was over every year ($501.7M) while permanent salaries came in $844.1M under."
summary: >-
  Budget-vs-actual analysis of 445,088 real public budget and spending records (FY2019–FY2026), with a native
  Excel 2019 workbook and a native Power BI report that both reconcile to SQL.
kpis:
  - { label: "FY2026 spending vs budget", value: "+1.5%", context: "+$78.6M" }
  - { label: "Overtime over budget", value: "$501.7M", context: "8 years, every year over" }
  - { label: "Property tax vs budget", value: "+8.9%", context: "average beat, 8 of 8 years" }
  - { label: "Validation", value: "69 + 30", context: "Excel checks + DAX checks" }
charts:
  - id: spendvar
    data: financial-performance.json
    key: spend_var
    alt: "Bar chart of General Fund spending variance versus the original budget by fiscal year: over budget in every year from FY2019 to FY2026 except FY2023 (minus 0.4 percent); the largest overrun was 3.9 percent in FY2020."
    label_header: "Fiscal year"
  - id: overtime
    data: financial-performance.json
    key: overtime
    alt: "Grouped bar chart by fiscal year: overtime always above budget, permanent salaries always below budget."
    label_header: "Fiscal year"
    signed: true
    note: "Overtime over and salaries under in the same years is consistent with vacancies being covered by overtime; the data cannot prove that link."
status_table:
  - { stage: "AI-assisted development (SQL, Python, documentation)", state: done, text: "Complete" }
  - { stage: "Technical validation", state: done, text: "27 SQL checks · independent pandas tests pass" }
  - { stage: "Native Excel workbook (Excel 2019)", state: done, text: "Power Query, formulas, PivotTables and slicers; 69 of 69 checks run in real Excel" }
  - { stage: "Native Power BI report", state: done, text: "6 pages, tested in Power BI Desktop; 30 of 30 DAX measures match SQL" }
  - { stage: "Independently rebuilt by Sathvika", state: wait, text: "In progress, tracked in AUTHORSHIP.md" }
---

## Executive summary

The General Fund is San Francisco's main operating fund: $5.34B of operating spending and $7.40B of revenue in FY2026. Comparing actual results with the **original adopted budget** over eight years:

1. **Spending ran over budget in 7 of 8 years** (+0.7% to +3.9%); the eight-year overrun is $652.2M. In FY2026 it was +1.5% ($78.6M), led by Public Health.
2. **Overtime ran over budget every year, $501.7M in total**, peaking at +166% in FY2022; Police, Sheriff and Fire account for 89%. **Permanent salaries came in $844.1M under budget**, under every year.
3. **Some departments miss in the same direction every year**: Fire, Superior Court and City Attorney over in all 8 years; Mayor, Juvenile Probation and Treasurer-Tax Collector under in all 8.
4. **Revenue forecasts are conservative**: property tax beat budget in all 8 years (+8.9% on average, $1.40B in total). Federal aid is the least predictable source (47% mean absolute error).

## Business problem

Budget analysts need to know which variances are noise and which are **structural**: lines that miss the same way every year should be re-based, not explained again each quarter.

## Data and approach

DataSF open data (ODC-PDDL, public domain): the Budget and the Spending & Revenue datasets, 445,088 records, modelled in DuckDB. Budget and actuals are aligned to one grain with a full outer join, so every variance is a simple subtraction. The "core" scope (General Fund operating, excluding transfers and internal allocations) is a documented rule. 27 SQL checks cover totals, keys and reconciliation.

## Findings


Details and every figure's source query: [docs/07_findings.md](https://github.com/Sathvika2404/financial-performance-analytics/blob/main/docs/07_findings.md).

## Recommendations (proposals)

1. Re-base overtime and permanent-salary budgets together, using vacancy rates.
2. Flag lines that missed in the same direction 3+ years in a row for budget review.
3. Publish a forecast-error band with each revenue line; treat federal aid as a range.

## Excel workbook (native, Excel 2019)

A Power Query table of 15,397 lines feeds a formula-driven dashboard with a fiscal-year selector, conditional-format variance matrices and two PivotTables with shared slicers. It uses no XLOOKUP, FILTER or dynamic arrays, so it runs in Excel 2016/2019; the modern equivalents are documented. A script reopens it in Excel, refreshes it and runs 69 checks.

<figure class="shot" markdown="1">
[![Excel dashboard: KPI tiles for the selected fiscal year, budget versus actual charts and the largest over- and underspends](/static/img/projects/financial/excel_01_dashboard.jpg){ width="1398" loading="lazy" }](/static/img/projects/financial/excel_01_dashboard.jpg "Open full size")
<figcaption>Excel 2019 dashboard driven by a fiscal-year selector.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Two PivotTables sharing fiscal-year and organization-group slicers](/static/img/projects/financial/excel_02_pivots_slicers.jpg){ width="1451" loading="lazy" }](/static/img/projects/financial/excel_02_pivots_slicers.jpg "Open full size")
<figcaption>PivotTables with shared slicers.</figcaption>
</figure>

## Power BI report (native)

Six pages (Executive Overview, Department Variance, Persistent Patterns, Overtime & Personnel, Revenue Forecasting, hidden QA) built as a Power BI Project and tested in Power BI Desktop. 30 of 30 DAX measures match the validated SQL.

<figure class="shot" markdown="1">
[![Power BI Executive Overview: budget versus actual KPI cards and variance by year](/static/img/projects/financial/01_executive_overview.jpg){ width="1419" loading="lazy" }](/static/img/projects/financial/01_executive_overview.jpg "Open full size")
<figcaption>Executive Overview.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Overtime and Personnel page: overtime over budget and permanent salaries under budget by year](/static/img/projects/financial/04_overtime_personnel.jpg){ width="1419" loading="lazy" }](/static/img/projects/financial/04_overtime_personnel.jpg "Open full size")
<figcaption>Overtime &amp; Personnel: the two variances move in opposite directions.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Persistent Patterns page: departments over or under budget in every year](/static/img/projects/financial/03_persistent_patterns.jpg){ width="1419" loading="lazy" }](/static/img/projects/financial/03_persistent_patterns.jpg "Open full size")
<figcaption>Persistent Patterns: departments that miss the same way every year.</figcaption>
</figure>

## Limitations

Original adopted budget only: mid-year supplemental appropriations aren't in the data, so overruns are overstated by whatever was added mid-year. Snapshot downloaded 24 Dec 2026; the City can revise actuals. Overtime and salary variances are associations: the data has no vacancy counts. Power BI was tested in Desktop only; Excel in Excel 2019 on Windows.
