"""The page shell shared by every page: layout, header nav, and writing site/."""
import shutil
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
SITE_NAME = "D2R Tools"
CURRENT = ' aria-current="page"'


@dataclass
class Page:
    file: str        # path in site/, e.g. "leveling.html"
    section: str     # header group; pages in the same section sit together
    label: str       # link text in the header
    title: str       # <h1> and <title>
    theme: str       # selects the accent color in site.css
    body: str        # everything below the page header
    lede: str = ""   # one-paragraph intro under the title, as HTML
    styles: list = field(default_factory=list)   # extra stylesheets in static/
    scripts: list = field(default_factory=list)  # scripts in static/


def template(name, **slots):
    """Fill templates/<name> with already-escaped HTML."""
    return Template((TEMPLATES / name).read_text(encoding="utf-8")).substitute(slots)


def nav(pages, current):
    sections = {}
    for p in pages:
        sections.setdefault(p.section, []).append(p)
    parts = [f'<a class="brand" href="{pages[0].file}">{escape(SITE_NAME)}</a>']
    for section, members in sections.items():
        label = f'<span class="label">{escape(section)}</span>' if len(members) > 1 else ""
        links = "".join(
            f'<a href="{p.file}"{CURRENT if p is current else ""}>{escape(p.label)}</a>' for p in members)
        parts.append(f'<span class="group">{label}{links}</span>')
    return f'<nav class="site-nav" aria-label="Site">{"".join(parts)}</nav>'


def render(pages, page):
    return template(
        "layout.html",
        site_name=escape(SITE_NAME),
        title=escape(page.title),
        theme=page.theme,
        nav=nav(pages, page),
        lede=f'<p class="lede">{page.lede}</p>' if page.lede else "",
        body=page.body,
        styles="\n".join(f'<link rel="stylesheet" href="{s}">' for s in page.styles),
        scripts="\n".join(f'<script src="{s}" defer></script>' for s in page.scripts),
    )


def write(pages, out):
    """Write every page and the static files into `out`, replacing what was there."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    for f in STATIC.iterdir():
        shutil.copy(f, out / f.name)
    for page in pages:
        (out / page.file).write_text(render(pages, page), encoding="utf-8")
