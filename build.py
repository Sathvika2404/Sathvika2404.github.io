"""Static site builder for the portfolio.

Usage:
    python build.py            # preview build -> _site/ (shows pending items, marked)
    python build.py --release  # release build -> _site/ (pending items excluded)
    python build.py --serve    # preview build + local server on http://localhost:8000

Content lives in content/site.yml and content/projects/*.md. Templates are in
templates/, static assets in static/. No other build tooling is required.
"""
from __future__ import annotations

import argparse
import datetime as dt
import functools
import http.server
import json
import re
import shutil
import socketserver
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"

PROJECT_STATUSES = {
    "published": "Published",          # validated and approved -> featured
    "review": "In review",             # complete, awaiting Sathvika's approval
    "in-development": "In development",
    "planned": "Planned",
}


def load_project(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: missing YAML front matter")
    meta = yaml.safe_load(m.group(1))
    body_md = m.group(2)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists", "md_in_html"],
                           extension_configs={"toc": {"toc_depth": "2"}})
    meta["body_html"] = md.convert(body_md)
    meta["toc"] = [t for t in md.toc_tokens]
    meta.setdefault("charts", [])
    meta.setdefault("kpis", [])
    for optional in ("og_image", "repo", "headline_finding", "thumbnail", "summary", "question"):
        meta.setdefault(optional, None)
    meta.setdefault("status_table", [])
    for chart in meta["charts"]:
        data = json.loads((CONTENT / "data" / chart["data"]).read_text(encoding="utf-8"))
        if chart.get("key"):
            data = data[chart["key"]]
        for optional in ("title", "note", "label_header"):
            chart.setdefault(optional, None)
        chart.setdefault("alt", data.get("title", "Chart"))
        data["signed"] = bool(chart.get("signed"))
        chart["spec"] = data
        chart["json"] = json.dumps(data, separators=(",", ":"))
    if meta.get("status") not in PROJECT_STATUSES:
        raise ValueError(f"{path.name}: unknown status {meta.get('status')!r}")
    meta["status_label"] = PROJECT_STATUSES[meta["status"]]
    return meta


def filter_pending(node, release: bool, excluded: list, trail: str = ""):
    """Recursively drop items whose status is 'pending' in release mode."""
    if isinstance(node, list):
        kept = []
        for i, item in enumerate(node):
            if isinstance(item, dict) and item.get("status") == "pending" and release:
                excluded.append(f"{trail}[{i}] {item.get('note') or item.get('name') or item.get('label') or item.get('text', '')[:60]}")
                continue
            kept.append(filter_pending(item, release, excluded, f"{trail}[{i}]"))
        return kept
    if isinstance(node, dict):
        return {k: filter_pending(v, release, excluded, f"{trail}.{k}") for k, v in node.items()}
    return node


def build(release: bool) -> list[str]:
    site = yaml.safe_load((CONTENT / "site.yml").read_text(encoding="utf-8"))
    excluded: list[str] = []
    site = filter_pending(site, release, excluded, "site")
    if release and isinstance(site.get("resume"), dict) and site["resume"].get("status") == "pending":
        excluded.append("site.resume (PDF not yet approved)")
        site["resume"] = None
    if isinstance(site.get("resume"), dict):
        # Never link to a PDF that has not been generated yet.
        site["resume"]["available"] = (ROOT / site["resume"]["public_pdf"]).is_file()
        if release and not site["resume"]["available"]:
            excluded.append("site.resume (PDF file missing)")
            site["resume"] = None

    projects = [load_project(p) for p in sorted((CONTENT / "projects").glob("*.md")) if not p.name.startswith("_")]
    projects.sort(key=lambda p: p.get("order", 99))
    if release:
        # Only published projects get pages; others appear in the roadmap list only.
        for p in projects:
            if p["status"] == "review":
                excluded.append(f"project {p['slug']} (status: review — not yet approved for publication)")
                p["status"], p["status_label"] = "in-development", PROJECT_STATUSES["in-development"]
    featured_statuses = {"published"} if release else {"published", "review"}
    featured = [p for p in projects if p["status"] in featured_statuses]
    roadmap = [p for p in projects if p["status"] not in featured_statuses]
    published_slugs = {p["slug"] for p in featured}

    # Empty _site in place (a local server may hold the folder open on Windows).
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(ROOT / "static", OUT / "static")
    assets = ROOT / "assets"
    if assets.exists():
        shutil.copytree(assets, OUT / "assets")

    env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                      autoescape=select_autoescape(["html"]), undefined=StrictUndefined,
                      trim_blocks=True, lstrip_blocks=True)
    # Replace [[chart:id]] markers in case-study bodies with rendered figures.
    chart_tpl = env.get_template("_chart.html")
    for p in projects:
        charts = {c["id"]: c for c in p["charts"]}

        def _sub(m, charts=charts, slug=p["slug"]):
            cid = m.group(1)
            if cid not in charts:
                raise ValueError(f"{slug}: unknown chart marker {cid!r}")
            return chart_tpl.render(chart=charts[cid])
        p["body_html"] = re.sub(r"<p>\[\[chart:([\w-]+)\]\]</p>", _sub, p["body_html"])

    common = dict(site=site, release=release, featured=featured, roadmap=roadmap,
                  projects=projects, published_slugs=published_slugs,
                  build_date=dt.date.today().isoformat(), year=dt.date.today().year,
                  statuses=PROJECT_STATUSES)

    pages = [("index.html", "index.html", {"page": "home", "title": None, "path": "/"}),
             ("projects.html", "projects/index.html", {"page": "projects", "title": "Projects", "path": "/projects/"}),
             ("about.html", "about/index.html", {"page": "about", "title": "About", "path": "/about/"}),
             ("resume.html", "resume/index.html", {"page": "resume", "title": "Resume", "path": "/resume/"}),
             ("404.html", "404.html", {"page": "404", "title": "Page not found", "path": "/404.html"})]
    for p in featured:
        pages.append(("project.html", f"projects/{p['slug']}/index.html",
                      {"page": "project", "title": p["title"], "path": f"/projects/{p['slug']}/", "project": p}))

    sitemap = []
    for template, dest, ctx in pages:
        html = env.get_template(template).render(**common, **ctx)
        target = OUT / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        if ctx["page"] != "404":
            sitemap.append(site["base_url"] + ctx["path"])

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in sitemap) + "</urlset>\n", encoding="utf-8")
    robots = "User-agent: *\nAllow: /\nSitemap: " + site["base_url"] + "/sitemap.xml\n"
    if not release:
        robots = "User-agent: *\nDisallow: /\n"  # never index a preview build
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    return excluded


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release", action="store_true", help="exclude pending content")
    ap.add_argument("--serve", action="store_true", help="serve _site on localhost:8000")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    excluded = build(release=args.release)
    mode = "RELEASE" if args.release else "PREVIEW"
    print(f"[{mode}] built {OUT}")
    if excluded:
        print(f"[{mode}] excluded {len(excluded)} pending item(s):")
        for e in excluded:
            print("   -", e)
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
            print(f"Serving http://localhost:{args.port}/  (Ctrl+C to stop)")
            httpd.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
