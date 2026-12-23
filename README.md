# Sathvika Bolishetty: analytics portfolio

Source for **https://sathvika2404.github.io**: a static portfolio site for Data Analyst, BI Analyst and Power BI roles.

- **No framework, no JavaScript build:** Python + Jinja2 render plain HTML, and the CSS and JS are hand-written, dependency-free files.
- **Light and dark themes**, responsive, accessible: skip link, semantic headings, keyboard navigation, and charts that come with data tables.
- **Content lives in two places:** `content/site.yml` (profile, experience, skills) and `content/projects/*.md` (case studies).
- **Pending content is safe by design:** anything marked `status: pending` shows with a badge in the preview build and is **automatically excluded** from the release build that gets deployed.

## Quick start

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python build.py --serve          # preview at http://localhost:8000 (shows pending items)
python build.py --release        # exactly what gets deployed
python -m pytest -q              # link, accessibility, privacy and release checks
```

## Deployment

`.github/workflows/deploy.yml` runs on every push to `main`: tests, then `build.py --release`, then deploy to GitHub Pages. Pull requests run the tests only.

One-time setup (repo owner): **Settings ▸ Pages ▸ Source: GitHub Actions**. On a free GitHub plan, Pages requires the repository to be public.

## Structure

| Path | Purpose |
|------|---------|
| `content/site.yml` | Profile, links, experience, education, skills |
| `content/projects/*.md` | One file per project: YAML front matter (status, KPIs, charts) + Markdown case study |
| `content/data/*.json` | Chart data exported by each project's pipeline |
| `templates/` | Jinja2 templates |
| `static/` | CSS, JS, images |
| `assets/resume/` | Public resume PDF (**no phone number**) |
| `tests/test_site.py` | Automated checks |

See [MAINTENANCE.md](MAINTENANCE.md) for how to update content.

## License

Code: MIT. Written content and project write-ups © Sathvika Bolishetty.
