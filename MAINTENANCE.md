# Maintaining the site

Every change follows the same loop: **edit a text file → preview → run the tests → commit → push.** GitHub Actions publishes the site automatically.

```powershell
python build.py --serve      # look at it
python -m pytest -q          # must pass
git add -A; git commit -m "content: <what changed>"; git push
```

## Common updates

### Confirm a pending item
In `content/site.yml`, change `status: pending` to `status: confirmed` (and remove `note:`). Example: the LinkedIn link, or the internship's first bullet once you confirm "500+ records / 7 operations".

### Publish a finished project
1. Copy the latest chart data from the project repo: `outputs/web/<slug>.json` → `content/data/`.
2. In `content/projects/<slug>.md`, set `status: published`.
3. **Before publishing, check:** the repo is public, the numbers on the page match the repo's `results.json` (a test checks the flagship automatically), and `AUTHORSHIP.md` is up to date.

### Add native Power BI or Tableau screenshots
Save them as `static/img/projects/<slug>-<page>.png` (1600 px wide), then add to the case study:
```markdown
![Executive Overview page of the native Power BI report, showing ...](/static/img/projects/retail-profitability-executive.png)
```
Write a real description in the alt text. Then change the "Dashboard" section text from "not a Power BI report" to describe the native report, **only after** the KPI reconciliation checklist passes.

### Start a new project page
Copy an existing roadmap file (e.g. `content/projects/supply-chain.md`), keep `status: in-development` while it's being built, and fill in the front matter fields used by `retail-profitability.md` once it's ready for review.

### Update the resume
Replace `assets/resume/Sathvika-Bolishetty-Resume.pdf` (the **public** version, without phone number) and set `resume.status: confirmed` in `site.yml`. Never put the application version (with phone) in this repository. `.gitignore` blocks `*application*.pdf`.

### Add a skill
Add it under the right group in `site.yml`. Put a project slug in `evidence:` only if that published project actually demonstrates it.

## Status values

| Where | Value | Effect |
|-------|-------|--------|
| Any item in `site.yml` | `confirmed` | Shown everywhere |
| | `pending` | Shown in preview with a badge; removed from release |
| Project front matter | `published` | Featured on home page, has its own page |
| | `review` | Full page in preview only; listed as "in development" in release |
| | `in-development`, `planned` | Listed in the roadmap only |

## Rules this site follows
- No phone number, home address or GPA anywhere (a test enforces this).
- No proficiency percentages or star ratings.
- Web charts are labelled as previews, not as Power BI or Tableau reports.
- Every number on a project page comes from that project's code and outputs.
