---
slug: customer-retention
order: 3
status: published
title: "Customer Retention & Churn Analytics"
domain: "E-commerce · Customer analytics"
tools: ["SQL", "DuckDB", "Python", "scikit-learn", "SciPy", "Power BI", "DAX"]
repo: "https://github.com/Sathvika2404/customer-retention-analytics"
thumbnail: "static/img/projects/retention/01_executive_overview.jpg"
question: "Who comes back, who leaves, and does a machine-learning model beat a simple RFM rule?"
headline_finding: "Only 21% of new customers order again the next month. A leakage-safe churn model tied with the RFM score (AUC 0.769 vs 0.766)."
summary: >-
  Cohort, RFM and churn analysis of 1.07M real e-commerce transaction lines, with a time-based, leakage-safe model
  compared against simple baselines and a native Power BI report reconciled to SQL.
kpis:
  - { label: "Month-1 retention", value: "21%", context: "18% still active in month 12" }
  - { label: "Early second order", value: "3.1×", context: "year-one spend (£2,539 vs £817)" }
  - { label: "Top 10% of customers", value: "63%", context: "of net revenue" }
  - { label: "Model vs RFM AUC", value: "0.769 vs 0.766", context: "difference CI −0.002 to +0.007" }
charts:
  - id: retention
    data: customer-retention.json
    key: curve
    alt: "Bar chart of the share of a new customer cohort that orders in each of the 12 months after the first order: 21 percent in month 1, falling to about 14 percent in months 10 and 11 and 18 percent in month 12."
    label_header: "Months since first order"
    note: "Pooled across complete cohorts; partial months and left-censored cohorts are excluded."
  - id: segments
    data: customer-retention.json
    key: segments
    alt: "Horizontal bar chart comparing each RFM segment's share of customers with its share of revenue. Champions are 26 percent of active customers and 68 percent of revenue."
    label_header: "Segment"
status_table:
  - { stage: "AI-assisted development (SQL, Python, documentation)", state: done, text: "Complete" }
  - { stage: "Technical validation", state: done, text: "17 SQL checks pass (8 documented warnings) · 9 independent pandas tests pass" }
  - { stage: "Native Power BI report", state: done, text: "5 pages plus drill-through, tested in Power BI Desktop; 30 of 30 DAX results match SQL/Python" }
  - { stage: "Independently rebuilt by Sathvika", state: wait, text: "In progress, tracked in AUTHORSHIP.md" }
---

## Findings

A UK online gift wholesaler (UCI Online Retail II, Dec 2009 – Dec 2011, 5,852 customers, £19.6M revenue) has no subscriptions, so "churn" here means **inactivity: 90 days without an order**. That threshold comes from the data: 81% of repeat orders arrive within 90 days. It is not contractual churn, and the project never calls it that.

- **Most new customers don't come back:** 21% order again the next month; 18% are active in month 12.
- **The second order is the moment that matters:** customers who reorder within 90 days spend **3.1×** more in their first year.
- **Value is concentrated:** the top 10% of customers bring 63% of net revenue; Champions (26% of active customers) bring 68%.
- **645 valuable customers are slipping:** the At-risk segment (frequent buyers silent for a median 121 days) spent £0.80M last year.
- **The model ties with RFM:** logistic regression AUC 0.769 vs the RFM score's 0.766 (difference CI −0.002 to +0.007); both beat recency alone (0.707).

## How the model avoids leakage

Features are computed only from data before a cut-off date; the label is whether the customer orders in the 90 days after it. Training and test sets use **different cut-off dates** (time-based validation), not a random split. The model is compared with two baselines (recency alone, RFM score) using bootstrap confidence intervals.

## Recommendations (proposals to test with control groups)

1. Run weekly retention lists on the **RFM score**: as accurate as the model and easier to explain.
2. Make the **second order within 90 days** the main goal of new-customer marketing.
3. Contact the **At-risk** segment first.

## Power BI report (native)

<figure class="shot" markdown="1">
[![Power BI cohort retention heat map by first-order month and months since first order](/static/img/projects/retention/02_cohort_retention.jpg){ width="1276" loading="lazy" }](/static/img/projects/retention/02_cohort_retention.jpg "Open full size")
<figcaption>Cohort retention heat map.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI RFM segments page: customers and revenue by segment](/static/img/projects/retention/03_customer_segments.jpg){ width="1276" loading="lazy" }](/static/img/projects/retention/03_customer_segments.jpg "Open full size")
<figcaption>RFM segments: Champions are 26% of active customers and 68% of revenue.</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI churn risk page: scored customers by risk band and a call list](/static/img/projects/retention/04_churn_risk.jpg){ width="1276" loading="lazy" }](/static/img/projects/retention/04_churn_risk.jpg "Open full size")
<figcaption>Churn risk and call list (revenue at risk is an estimate).</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Power BI model evaluation page: ROC AUC of the model and baselines, and calibration](/static/img/projects/retention/05_model_evaluation.jpg){ width="1276" loading="lazy" }](/static/img/projects/retention/05_model_evaluation.jpg "Open full size")
<figcaption>Model vs baselines.</figcaption>
</figure>

## Limitations

Inactivity, not contractual churn; two years of data from one wholesaler; guest orders (no customer id) are excluded from customer metrics; "revenue at risk" is an estimate from predicted probabilities.
