---
slug: supply-chain
order: 4
status: published
title: "Supply Chain & Procurement Analytics"
domain: "Wholesale distribution · Operations"
tools: ["SQL Server", "Python", "DuckDB", "Snowflake SQL", "ELT", "Power BI", "DAX"]
repo: "https://github.com/Sathvika2404/supply-chain-analytics"
question: "Why do 1 in 9 orders miss on-time-in-full, and why is so much cash tied up in stock?"
headline_finding: "Nine of 227 items cause 98% of backorders and take 99.97% of procurement spend, yet their stock ledger doesn't reconcile."
summary: >-
  A Snowflake-ready ELT pipeline (SQL Server → Parquet → DuckDB SQL, transpiled for Snowflake) and a native Power BI
  operations report over 231K order lines and 237K stock movements, with 30 of 30 DAX measures reconciled to SQL.
kpis:
  - { label: "OTIF rate", value: "88.9%", context: "66,057 customer orders" }
  - { label: "Open backorders", value: "3,080", context: "$5.35M, median age 393 days" }
  - { label: "Excess inventory", value: "94.5%", context: "$449.3M beyond 12 months of demand" }
  - { label: "Validation", value: "15 + 9 + 30", context: "SQL checks, pytest, DAX checks" }
charts:
  - id: concentration
    data: supply-chain.json
    key: concentration
    alt: "Horizontal bar chart: the 9 ledger-exception items are 4.0 percent of items and 2.7 percent of sales revenue, but 97.8 percent of backordered lines and 99.97 percent of procurement spend."
    label_header: "Measure"
  - id: otif
    data: supply-chain.json
    key: otif
    alt: "Bar chart of OTIF rate by order year: 89.7 percent in 2013, 88.9 percent in 2014, 88.5 percent in 2015 and 88.5 percent in 2016."
    label_header: "Year"
status_table:
  - { stage: "AI-assisted development (ETL, SQL, Python, documentation)", state: done, text: "Complete" }
  - { stage: "Technical validation", state: done, text: "15 of 15 SQL checks · 9 independent pandas tests pass" }
  - { stage: "Snowflake", state: wait, text: "SQL generated and syntax-checked; not yet executed on a Snowflake account" }
  - { stage: "Native Power BI report", state: done, text: "6 pages, refreshed in Power BI Desktop; 30 of 30 DAX measures match SQL. Screenshots pending" }
  - { stage: "Independently rebuilt by Sathvika", state: wait, text: "Not started" }
---

## Findings

Microsoft's WideWorldImporters is a **simulated** US wholesale distributor (Jan 2013 – May 2016). The findings describe the simulation; the methods, and reporting anomalies instead of cleaning them away, are the point.

1. **OTIF is 88.9%, and 99.8% of failures are backorders.** First shipments are on time 99.98% of the time; 7,296 of the 7,307 failed orders shipped split, and every delivered backorder arrived late.
2. **Nine items cause 97.8% of backordered lines.** 3,080 backorders worth $5.35M are still open (median age 393 days), affecting 653 of 663 customers.
3. **The same nine items take 99.97% of $946.7M procurement spend, and their stock ledger doesn't add up:** 139.4M units booked as received against 378.5K sold, yet 251 on hand. The other 218 items reconcile exactly.
4. **Everything else is overstocked:** a median 15.7 years of supply; annualised turnover 0.04–0.06×.
5. **Planning data is stale and supply is concentrated:** suppliers deliver in 1–3 days while the item master says 2–20; two suppliers hold 99.98% of spend.

## Architecture

SQL Server backup → Python extract to Parquet → DuckDB staging, star-schema model, analysis and validation SQL → Power BI. The same SQL is transpiled to Snowflake with sqlglot; it is syntax-checked but has not been run on Snowflake. A recursive CTE rolls backorders (some backordered twice) up to the customer's original order.

## Recommendations (proposals)

1. **Hold purchasing on the nine items and reconcile receipts** (three-way match, physical count) before buying more.
2. **Clear the backorder queue:** contact waiting customers; ship or cancel backorders older than 90 days.
3. **Reduce excess stock:** stop replenishing items with 5+ years of supply.
4. **Refresh lead times** from observed receipts, and **qualify a second source**.

## Validation

15 SQL checks (including stock issues = invoiced quantity and rebuilt month-end stock = on-hand), 9 independent pandas tests, and 30 DAX measures checked against SQL in the live report. Validation caught an OTIF definition error that had overstated performance (93.2% → 88.9%).

## Limitations

Simulated data (instant supplier delivery, no late POs, the ledger break); stock valued at current cost; carrying cost is a what-if assumption; Snowflake execution pending.
