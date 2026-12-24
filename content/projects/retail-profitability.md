---
slug: retail-profitability
order: 1
status: review          # review -> visible in preview only; set to "published" after approval
title: "Retail Sales & Profitability Analytics"
domain: "Retail · Profitability"
tools: ["SQL", "DuckDB", "Python", "pandas", "Power BI", "DAX", "Power Query"]
repo: "https://github.com/Sathvika2404/retail-profitability-analytics"
thumbnail: "static/img/projects/retail/01_executive_overview.jpg"
og_image: "static/img/projects/retail-profitability-og.png"
question: "Revenue fell two years in a row. Is it price, volume, product mix, discounting, stores or currency?"
headline_finding: "Margin held at 56%. Product mix explained $1.88M of the $2.36M decline in 2025."
summary: >-
  A validated star schema over 224K multi-currency order lines, 13 analytical SQL queries,
  a price–volume–mix revenue bridge, and an automated test suite that recomputes every
  headline number independently.
kpis:
  - { label: "Net sales 2025", value: "$29.3M", context: "−7.5% vs. 2024" }
  - { label: "Gross margin", value: "56.0%", context: "55.8–56.1% every year" }
  - { label: "Mix effect", value: "−$1.88M", context: "of −$2.36M change" }
  - { label: "Validation", value: "28 + 9", context: "SQL checks + pandas tests" }
charts:
  - id: annual
    data: retail-profitability.json
    key: annual
    alt: "Grouped bar chart of net sales and gross profit by year, 2017 to 2025. Net sales peak at 43.8 million dollars in 2023, then fall to 31.6 million in 2024 and 29.3 million in 2025."
    label_header: "Year"
  - id: pvm
    data: retail-profitability.json
    key: pvm
    alt: "Bar chart of the 2024 to 2025 net sales change by driver: price plus 1.6 thousand, volume minus 0.50 million, mix minus 1.88 million, new products plus 0.27 million, lost products minus 0.26 million dollars."
    label_header: "Driver"
    signed: true
    note: "The five effects sum exactly to the −$2,362,201 change in net sales (validated in SQL and recomputed in pandas)."
  - id: discount
    data: retail-profitability.json
    key: discount
    alt: "Bar chart of gross margin by discount depth, 2017 to 2025: 58.4 percent with no discount, 57.2 percent at 0 to 5 percent, 54.7 percent at 5 to 10 percent, 52.9 percent at 10 to 15 percent."
    label_header: "Discount band"
    note: "Historical association only. Discounts were not randomly assigned, so this does not measure what discounts caused."
  - id: category
    data: retail-profitability.json
    key: category
    alt: "Horizontal bar chart of 2025 gross profit by category. Computers lead with 5.9 million dollars, followed by cell phones at 3.1 million and home appliances at 2.6 million; games and toys are lowest at 0.17 million."
    label_header: "Category"
status_table:
  - { stage: "AI-assisted development (SQL, Python, documentation)", state: done, text: "Complete" }
  - { stage: "Technical validation", state: done, text: "28 SQL checks (27 pass, 1 documented warning) · 9 independent pandas tests pass" }
  - { stage: "Native Power BI report", state: done, text: "7 pages, built as a Power BI Project and tested in Power BI Desktop" }
  - { stage: "Power BI reconciliation (DAX vs. SQL)", state: done, text: "36 of 36 DAX measures match the validated SQL" }
  - { stage: "Independently rebuilt by Sathvika", state: wait, text: "In progress, tracked in AUTHORSHIP.md" }
---

## Executive summary

Contoso, a fictional consumer-electronics retailer, has operated 73 physical stores in 8 countries (57 open in 2025) plus an online store, selling in 5 currencies. Net sales peaked at **$43.8M in 2023**, then fell **27.8% in 2024** and **7.5% in 2025, to $29.3M**. Gross margin stayed between **55.8% and 56.1% in every year**.

> **The decline is a revenue problem, not a margin problem.** In 2025 it came mainly from customers buying a lower-priced mix of products. Like-for-like prices were flat.

<div class="callout" markdown="1">
**About the data.** This is SQLBI's *synthetic* Contoso dataset (MIT license), chosen because it has realistic multi-table structure, costs, discounts, stores and currencies. Trends like the 2023 peak are generator settings. The project demonstrates method; it makes no claims about a real company. **Returns aren't in the data and weren't simulated.**
</div>

## Business problem

Leadership needed to know **why revenue was falling and where to act**, with every number traceable. The stakeholder questions were:

- **Finance:** is margin eroding? How much of growth is currency?
- **Merchandising:** which categories and products drive profit, and which should be reviewed?
- **Pricing:** do deeper discounts pay for themselves?
- **Store operations:** which stores and countries under-perform, measured fairly?

## Data and quality

| | |
|---|---|
| Source | SQLBI Contoso Data Generator V2, 100K-order CSV release, SHA-256 verified |
| Size | 223,974 order lines · 93,470 orders · 2,517 products · 74 stores · 5 currencies |
| Period | May 2016 – Dec 2025 (2016 is partial and excluded from year-over-year headlines) |

The data is internally consistent, so the quality work focused on **proving** that and on catching **modeling** errors:

- 0 orphan keys across 5 relationships.
- 0 mismatches between the sales file and the order header and detail files.
- Exchange rates match the FX table on every line.
- 0 sales outside store open dates.
- **1 documented issue:** a store with a close date but a blank status, inferred as Closed and flagged.
- **A precision trap.** Prices carry 6 decimal places, and a 4-decimal staging type silently shifted totals by $0.53 and moved lines across discount-band edges. The independent tests caught it.
- **Historical prices.** The product table holds *today's* price, while historical lines differ by up to 2.5×. All analysis uses line-level prices.

## Data model

A star schema at **order-line grain**: `fact_sales` with five dimensions (`dim_date`, `dim_product`, `dim_store`, `dim_customer`, `dim_currency`), all many-to-one and single-direction. Customer names, addresses and birthdays are **excluded** from the model (data minimisation), and a test enforces it.

| Table | Role | Grain / rows | Joins to the fact on |
|-------|------|--------------|----------------------|
| `fact_sales` | Fact | 1 row per order line · 223,974 | — |
| `dim_date` | Dimension (marked date table) | 1 row per day, 2016–2026 | `order_date_key` |
| `dim_product` | Dimension | 2,517 products, category › subcategory | `product_key` |
| `dim_store` | Dimension | 74 stores incl. Online, size and open dates | `store_key` |
| `dim_customer` | Dimension | Geography and age band only | `customer_key` |
| `dim_currency` | Dimension | 5 currencies | `currency_code` |

The pipeline is: download and checksum → typed staging (explicit casts) → star schema → 13 analysis queries → 28 validation checks → Parquet for Power BI, plus CSV and JSON results.

## Findings

### 1. Revenue fell while margin held

[[chart:annual]]

Orders fell only 1.2% in 2025, but **average order value fell 6.3%**, to $1,864. The discount rate stayed between 5.8% and 6.1% of gross sales throughout, so discounting didn't creep up.

### 2. Product mix drove the 2025 decline

[[chart:pvm]]

A product-level **price–volume–mix bridge** splits the −$2.36M change:

- **−$1.88M mix:** the sales mix shifted toward lower-priced products.
- **−$0.50M volume.**
- **Flat like-for-like price.**
- New and lost products roughly offset each other.

The 2024 decline was different: mostly volume (−$7.41M) and lower prices (−$3.57M).

### 3. Deeper discounts went with lower margins, not more units

[[chart:discount]]

The margin decline holds **within every one of the 8 categories**. Units per line were essentially identical in every discount band (3.13–3.15). This is an association in historical data. Discounts weren't randomly assigned, so the right next step is a controlled test, not a policy change.

### 4. Profit is concentrated, and category performance diverged

[[chart:category]]

**26% of products (638 of 2,448) generated 80% of 2025 gross profit**, while 48% generated only 5%. Among categories:

- Computers is the largest, at 35.6% of sales, and fell 8.5%.
- TV & Video fell 35.4%.
- Cameras (+29.7%) and Audio (+23.8%) grew.

### 5. Online fell while store countries grew

Online is **54.9%** of 2025 sales and fell **18.0%**. US stores fell 9.9%, while stores in **all seven other countries grew** (Germany +49.6%). Online delivery times stayed near 3 days in 2024–2025 (8.8 days back in 2016), so there's no sign of a delivery problem behind it.

### 6. Per-m² rankings penalise large stores

Annualised net sales per m² range from **$56 to $741** across the 57 stores open in 2025, with a median of $168. Stores of 2,000 m² or more have a median of $125/m², against $189/m² for smaller stores (r = −0.59 between size and sales per m²). **That gap is largely mechanical:** size is the denominator, and in absolute terms bigger stores sell *more* per day (r = +0.50). So the right comparison is large stores against large stores, not one league table.

### 7. Currency barely mattered in 2025

Constant-currency growth was −7.1%, against −7.5% reported, an FX impact of −0.3 points. In 2022, by contrast, a stronger dollar cut reported growth by **7.0 points**.

## Recommendations

These are **proposals to test**, not measured outcomes:

1. **Diagnose the online decline first:** it's the largest channel, falling while every store country except the US grew. Next step: a customer-level cohort cut.
2. **Focus on order value, not price:** merchandising and attach-selling in higher-priced categories, tracked with a monthly mix measure.
3. **Run a controlled test before keeping 10–15% discounts.** That band carries a 5.5-point lower margin, with no difference in units per line.
4. **Review 153 "priority" products:** each meets three criteria (sales down more than 20%, bottom-quartile margin, Pareto class C). Together they're only 0.6% of sales.
5. **Benchmark large-format stores separately,** and report constant-currency growth alongside USD.

## Dashboard

The native Power BI report has seven pages. It was built as a Power BI Project (TMDL model and PBIR report), then opened, refreshed and tested in Power BI Desktop. A script runs **36 reconciliation checks** as DAX queries against the live model, and every one matches the validated SQL. The screenshots below are from Power BI Desktop with the Year slicer on 2025.

<figure class="shot" markdown="1">
[![Power BI Executive Overview page: seven KPI cards (net sales $29.28M, down 7.5%, gross margin 56.0%), monthly net sales with a flat margin line, net sales by category and growth by store country](/static/img/projects/retail/01_executive_overview.jpg){ width="1298" height="744" loading="lazy" }](/static/img/projects/retail/01_executive_overview.jpg "Open full size")
<figcaption>Executive Overview: revenue fell while margin held flat.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Profitability Drivers page: waterfall splitting the $2.36M decline into price, volume, mix, new and lost products, plus gross margin by discount band](/static/img/projects/retail/02_profitability_drivers.jpg){ width="1298" height="744" loading="lazy" }](/static/img/projects/retail/02_profitability_drivers.jpg "Open full size")
<figcaption>Profitability Drivers: product mix explains $1.88M of the $2.36M decline.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Products and Pareto page: top 50 products by gross profit with a cumulative share line, 638 class A products, and a product table with ABC classes](/static/img/projects/retail/03_products_pareto.jpg){ width="1298" height="744" loading="lazy" }](/static/img/projects/retail/03_products_pareto.jpg "Open full size")
<figcaption>Products &amp; Pareto: 26% of products produce 80% of gross profit. Right-click a product to drill through to its detail page.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Stores and Regions page: physical-store sales by country, a scatter of store size against annualised sales per square metre, and a store league table](/static/img/projects/retail/04_stores_regions.jpg){ width="1298" height="744" loading="lazy" }](/static/img/projects/retail/04_stores_regions.jpg "Open full size")
<figcaption>Stores &amp; Regions: sales per m² falls with store size, so stores are compared within size bands.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI Currency page: reported versus constant-currency growth by year, and a 2025 table by sales currency](/static/img/projects/retail/05_currency.jpg){ width="1298" height="744" loading="lazy" }](/static/img/projects/retail/05_currency.jpg "Open full size")
<figcaption>Currency: exchange rates explain only 0.3 points of the 2025 decline.</figcaption>
</figure>

What the report demonstrates: a star schema with a marked date table, 54 documented DAX measures (time intelligence, a price-volume-mix bridge using context transition, ABC classification, constant currency, space-weighted store productivity), synced slicers, a drill-through page and a hidden QA page.

The interactive charts higher up this page are a lightweight web preview drawn from the same validated SQL outputs. They are not a Power BI report.

## Validation

- **28 SQL checks** run on every build. They cover keys, referential integrity, consistency, validity, FX accuracy, totals reconciling to the cent, and the PVM summing exactly.
- **9 pytest tests** recompute the KPIs **in pandas directly from the raw CSV files**: totals, yearly KPIs, AOV, YoY, discount bands, the 2025 PVM, the Pareto count and constant currency. They must agree with SQL.

## Limitations

- **Synthetic data**, as noted above.
- **No returns**, so revenue is net of discounts but not of returns.
- **Correlation only for discounts.**
- **Analysis thresholds are judgement calls:** the PVM level and the underperformer rule are documented and easy to change.
- **The Power BI report runs locally.** It isn't published to Power BI Service, which needs a work account.
