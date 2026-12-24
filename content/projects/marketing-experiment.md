---
slug: marketing-experiment
order: 5
status: review
title: "Marketing Campaign & A/B Testing Analytics"
domain: "Marketing · Experimentation"
tools: ["Python", "SciPy", "Statistics", "DuckDB", "SQL", "Tableau"]
repo: "https://github.com/Sathvika2404/marketing-experiment-analytics"
thumbnail: "static/img/projects/marketing/ab_lift.png"
question: "Which e-mail actually causes purchases, and where is display-ad money wasted?"
headline_finding: "The Mens e-mail doubled conversion (0.57% → 1.25%) in a randomized test. A quarter of display campaigns took 39% of spend for 10% of conversions."
summary: >-
  A pre-specified A/B analysis of a randomized e-mail test (64,000 customers) and a SQL funnel and efficiency analysis
  of 16.5M display-ad impressions, keeping causal and observational evidence apart.
kpis:
  - { label: "Conversion lift (Mens e-mail)", value: "+0.68 pp", context: "95% CI 0.50–0.86, +119%" }
  - { label: "Randomization check", value: "p = 0.90", context: "no sample-ratio mismatch" }
  - { label: "Least-efficient campaigns", value: "39% → 10%", context: "share of spend → conversions" }
  - { label: "Display credit", value: "54%", context: "of post-click conversions touched" }
charts:
  - id: conv
    data: marketing-experiment.json
    key: conv
    alt: "Bar chart of two-week conversion rate by randomized group: no e-mail 0.57 percent, Mens e-mail 1.25 percent, Womens e-mail 0.88 percent."
    label_header: "Group"
  - id: quartiles
    data: marketing-experiment.json
    key: quartiles
    alt: "Grouped bar chart of campaign efficiency quartiles: the most efficient quarter takes 6 percent of spend and 47 percent of attributed conversions; the least efficient takes 39 percent of spend and 10 percent of conversions."
    label_header: "Quartile"
    note: "Observational: campaigns differ in audience and product, so this ranks efficiency, it does not prove cause. Cost is Criteo's transformed cost, not real money."
status_table:
  - { stage: "AI-assisted development (Python, SQL, documentation)", state: done, text: "Complete" }
  - { stage: "Technical validation", state: done, text: "Randomization checks pass · 8 of 8 SQL checks · 8 independent tests pass" }
  - { stage: "Tableau workbook", state: wait, text: "Generated from aggregate extracts; not yet opened and checked in Tableau" }
  - { stage: "Data publication", state: wait, text: "Raw data not redistributed; aggregate publication awaiting approval" }
  - { stage: "Independently rebuilt by Sathvika", state: wait, text: "Not started" }
---

## Findings

**Part A: e-mail A/B test (randomized, so the effects are causal).** Hillstrom's 64,000 recent customers were split into Mens e-mail, Womens e-mail and no e-mail. Hypotheses, metrics and the Holm correction were fixed before looking at outcomes; sample ratio (p = 0.90) and covariate balance (max |SMD| 0.014) confirm the randomization.

- **The Mens e-mail roughly doubles conversion:** 1.25% vs 0.57% (+0.68 pp, 95% CI 0.50–0.86), and adds $0.77 of spend per customer.
- **It beats the Womens e-mail head-to-head** on visits, conversions and spend.
- **The Womens e-mail works only for some customers** (exploratory): women-only buyers and new customers.
- **A "small" effect can be a big result:** Cohen's h is only 0.07, yet purchases double. Low base rates make standardized effect sizes misleading.
- **Break-even, under assumed 30–50% margin:** the Mens e-mail pays off below $0.23–$0.38 per e-mail. This is a threshold, not an observed ROI.

**Part B: display campaigns (observational).** 16.5M Criteo impressions, 675 campaigns, 438,730 post-click conversions.

- **Spend sits where it converts worst:** the least efficient quarter of campaigns takes 39.4% of spend for 9.9% of attributed conversions, at 31× the cost per conversion of the best quarter.
- **Frequency gets expensive:** cost per attributed user rises 5.6× from one impression to 21+.
- **Last-touch credit undervalues slow conversions:** 87% of conversions within an hour of the click are credited to display, versus 26% of those after a week.

<figure class="shot" markdown="1">
[![Dot-and-whisker chart of lift versus no e-mail with 95 percent confidence intervals for visit rate, conversion rate and spend; all intervals are above zero and the Mens e-mail is higher on every metric](/static/img/projects/marketing/ab_lift.png){ width="1600" loading="lazy" }](/static/img/projects/marketing/ab_lift.png "Open full size")
<figcaption>A/B lift with 95% confidence intervals (matplotlib chart).</figcaption>
</figure>

<figure class="shot" markdown="1">
[![Horizontal bar chart: share of post-click conversions credited to display falls from 87 percent under one hour to 26 percent after seven days](/static/img/projects/marketing/attribution_lag.png){ width="1120" loading="lazy" }](/static/img/projects/marketing/attribution_lag.png "Open full size")
<figcaption>Attribution credit by time from last click (matplotlib chart).</figcaption>
</figure>

## Recommendations

1. **Make the Mens e-mail the default,** keeping a 10% holdout to keep measuring lift. (Causal evidence.)
2. **Test a targeted Womens e-mail** for women-only and new buyers. (Hypothesis from segments.)
3. **Shift display budget gradually** from the least to the most efficient campaigns, watching marginal cost per conversion.
4. **Test a frequency cap,** and **measure display with a holdout** rather than last-touch credit.

## Dashboards

A Tableau workbook (8 sheets, 2 dashboards) is generated from the aggregate tables. It has **not yet been opened and checked in Tableau**, so it isn't shown here; the charts above are matplotlib.

## Limitations

Neither dataset has real cost and revenue together, so nothing here is an observed CAC or ROI. Criteo data is sub-sampled (its 36% CTR is not a benchmark) and its cost is transformed. Segment effects are exploratory.
