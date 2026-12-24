"""Automated checks on the built site. Run:  python -m pytest -q

Builds both variants into temporary copies and checks links, accessibility basics,
privacy rules and that the release build never contains pending content.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# A US phone number pattern; the public site must never contain one.
PHONE_RE = re.compile(r"(\+1[\s.-]?)?\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.imgs, self.ids, self.h1, self.headings = [], [], set(), 0, []
        self.lang = None
        self.title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag in ("link", "script") and (a.get("href") or a.get("src")):
            self.links.append(a.get("href") or a.get("src"))
        if tag == "img":
            self.imgs.append(a)
        if tag == "title":
            self.title = True
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
            if tag == "h1":
                self.h1 += 1


def build(tmp: Path, release: bool) -> Path:
    work = tmp / ("release" if release else "preview")
    shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns("_site", ".git", "tests", "__pycache__"))
    cmd = [sys.executable, str(work / "build.py")] + (["--release"] if release else [])
    subprocess.run(cmd, check=True, capture_output=True, cwd=work)
    return work / "_site"


@pytest.fixture(scope="module")
def sites(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("site")
    return {"preview": build(tmp, False), "release": build(tmp, True)}


def pages(site: Path):
    return sorted(site.rglob("*.html"))


def parse(path: Path) -> Page:
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


@pytest.mark.parametrize("variant", ["preview", "release"])
def test_internal_links_resolve(sites, variant):
    site = sites[variant]
    broken = []
    for f in pages(site):
        page = parse(f)
        for href in page.links:
            if href.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            path, _, frag = href.partition("#")
            if not path:  # same-page anchor
                if frag and frag not in page.ids and frag != "main" and frag != "contact":
                    broken.append(f"{f.relative_to(site)} -> #{frag}")
                continue
            target = site / path.lstrip("/")
            if target.is_dir() or path.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                broken.append(f"{f.relative_to(site)} -> {href}")
    assert not broken, broken


@pytest.mark.parametrize("variant", ["preview", "release"])
def test_accessibility_basics(sites, variant):
    problems = []
    for f in pages(sites[variant]):
        page = parse(f)
        name = f.relative_to(sites[variant])
        if page.lang != "en":
            problems.append(f"{name}: missing lang")
        if page.h1 != 1:
            problems.append(f"{name}: {page.h1} h1 elements")
        for img in page.imgs:
            if "alt" not in img:
                problems.append(f"{name}: img without alt {img.get('src')}")
        # no skipped heading levels going down (h2 -> h4)
        for prev, cur in zip(page.headings, page.headings[1:]):
            if cur > prev + 1:
                problems.append(f"{name}: heading jumps h{prev}->h{cur}")
                break
        html = f.read_text(encoding="utf-8")
        for m in re.finditer(r'role="img"(?![^>]*aria-label="[^"]+")', html):
            problems.append(f"{name}: role=img without aria-label")
    assert not problems, problems


@pytest.mark.parametrize("variant", ["preview", "release"])
def test_no_phone_numbers_or_gpa(sites, variant):
    hits = []
    for f in list(sites[variant].rglob("*.html")) + list(sites[variant].rglob("*.xml")):
        text = f.read_text(encoding="utf-8")
        if PHONE_RE.search(re.sub(r"<[^>]+>", " ", text)):
            hits.append(f"{f.name}: phone-like number")
        if re.search(r"\bGPA\b", text):
            hits.append(f"{f.name}: GPA")
    assert not hits, hits


def test_release_excludes_pending_and_unapproved(sites):
    site = sites["release"]
    text = "\n".join(f.read_text(encoding="utf-8") for f in pages(site))
    assert "badge-pending" not in text
    assert "Preview build" not in text
    assert "500+" not in text, "unconfirmed internship metric leaked into release"
    assert "linkedin.com/in/" not in text, "LinkedIn URL is pending confirmation"
    for md in (ROOT / "content" / "projects").glob("*.md"):
        published = any(l.strip() == "status: published" for l in md.read_text(encoding="utf-8").splitlines()[:15])
        assert (site / "projects" / md.stem).exists() == published, f"{md.stem}: release must contain exactly the published case studies"
    assert 'name="robots" content="noindex"' not in text
    assert "Disallow: /" not in (site / "robots.txt").read_text()


def test_preview_is_not_indexable(sites):
    site = sites["preview"]
    assert "Disallow: /" in (site / "robots.txt").read_text()
    assert 'name="robots" content="noindex"' in (site / "index.html").read_text(encoding="utf-8")


def test_web_preview_is_not_called_a_power_bi_report(sites):
    html = (sites["preview"] / "projects" / "retail-profitability" / "index.html").read_text(encoding="utf-8")
    assert "not a Power BI report" in html  # the web charts are labelled as a preview
    assert "36 reconciliation checks" in html
    assert "01_executive_overview.jpg" in html


def test_case_study_numbers_match_pipeline_results():
    """Headline numbers on the case study must equal the flagship pipeline's results.json."""
    import json
    results = ROOT.parent / "retail-profitability-analytics" / "outputs" / "results.json"
    if not results.exists():
        pytest.skip("flagship repo not checked out next to the site")
    r = json.loads(results.read_text(encoding="utf-8"))
    md = (ROOT / "content" / "projects" / "retail-profitability.md").read_text(encoding="utf-8")
    k25 = next(row for row in r["kpi_by_year"] if row["year"] == 2025)
    pvm = next(row for row in r["pvm"] if row["compare_year"] == 2025)
    expected = [
        f"${k25['net_sales'] / 1e6:.1f}M",                      # $29.3M
        f"{k25['gross_margin_pct'] * 100:.1f}%",                     # 56.0%
        f"−${abs(pvm['mix_effect']) / 1e6:.2f}M",                # −$1.88M
        f"{abs(k25['net_sales_yoy']) * 100:.1f}%",               # 7.5%
        f"{r['pareto_summary'][0]['products']:,}",               # 638
    ]
    missing = [e for e in expected if e not in md]
    assert not missing, missing
