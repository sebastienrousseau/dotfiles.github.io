#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0 OR MIT
# Copyright (c) 2015-2026 Sebastien Rousseau
"""Build dotfiles.io with ssg and its Opensource theme, as doc.dotfiles.io.

    python3 scripts/build-site.py [--out DIR] [--serve PORT]

Every page in content/ gets the site-wide fields below merged into its
front matter (a page's own value wins), ssg builds the result with the
theme in themes/ with our layouts/ over it, and the output is
then checked: every internal link
resolves, and no page references a third-party origin other than the
project's own links. Standard library only; needs ssg on PATH (or SSG=).
"""

from __future__ import annotations

import argparse
import base64
import functools
import hashlib
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://dotfiles.io/"
RELEASE = "v0.2.581"
AUTHOR_URL = "https://sebastienrousseau.com/"
COPYRIGHT_YEARS = f"© 2015–{date.today().year}"
AUTHOR_NAME = "Sebastien Rousseau"
COPYRIGHT_HOLDER = f"{COPYRIGHT_YEARS} {AUTHOR_NAME}"
COPYRIGHT_LICENCE = "Licensed under Apache-2.0 OR MIT."

TAGLINE = "Dotfiles for macOS, Linux, WSL and PowerShell: signed, attested and in every shell."
REPO = "github.com/sebastienrousseau/dotfiles"
# The theme puts "/" before an address of a `slug_`; one that starts with "/"
# itself names another site: "//doc.dotfiles.io/".
DOCS = "/doc.dotfiles.io/"

SITE = {
    # The keys of the Opensource theme for its top bar and its footer.
    "name": ".dotfiles",
    "brand_name": ".dotfiles",
    "author": AUTHOR_NAME,
    "language": "en-GB",
    "release_version": RELEASE,
    "locale_path": "/",
    "site_path": "/",
    "site_url": SITE_URL,
    "form_origin": "",
    "favicon_url": "/assets/logo.svg",
    "label_features": "Features",
    "slug_features": "#jobs",
    "label_docs": "Docs",
    "slug_getting_started": DOCS,
    "label_community": "Manual",
    "slug_contribute": DOCS + "manual/",
    "nav_extra_label": "Changelog",
    "nav_extra_url": f"https://{REPO}/blob/main/CHANGELOG.md",
    "label_faq": "Questions",
    "slug_faqs": "#questions",
    "nav_install_label": "Install",
    "nav_install_href": "#install",
    "nav_repo_label": ".dotfiles source code",
    "footer_tagline": TAGLINE,
    "label_getting_started": "Documentation",
    "label_read_guide": "Read the documentation",
    "label_command_reference": "Every command",
    "slug_documentation": DOCS + "reference/UTILS/",
    "slug_changelog": f"/{REPO}/blob/main/CHANGELOG.md",
    "label_about": "Where it runs",
    "slug_about": "#platforms",
    "package_label": "Releases",
    "package_url": f"https://{REPO}/releases/latest",
    "migration_label": "Install guide",
    "slug_migration": DOCS + "guides/INSTALL/",
    "label_api_reference": "Themes",
    "api_url": "https://doc.dotfiles.io/reference/THEMES/",
    "label_contributing": "The manual",
    "repo_url": f"https://{REPO}",
    "repo_label": "Source code",
    "label_contact": "Help",
    "slug_contact": DOCS + "guides/TROUBLESHOOTING/",
    "licence_href": DOCS + "manual/05-appendices/E-license/",
    "slug_terms": DOCS + "manual/05-appendices/E-license/",
    "label_terms": "Licence",
    "slug_security": DOCS + "security/SECURITY/",
    "slug_made_with": "/static-site-generator.com/",
    "app_id": "software",
    "app_name": ".dotfiles",
    "app_description": TAGLINE,
    "app_os": "macOS, Linux, Windows",
    "app_language": "Shell",
    "app_price_currency": "GBP",
    "app_license": '["https://spdx.org/licenses/Apache-2.0", "https://spdx.org/licenses/MIT"]',
    "copyright": f"{COPYRIGHT_HOLDER}. {COPYRIGHT_LICENCE}",
    "copyright_year": COPYRIGHT_YEARS.removeprefix("© "),
    "copyright_holder": AUTHOR_NAME,
    "copyright_url": AUTHOR_URL,
    "author_name": AUTHOR_NAME,
    "author_url": AUTHOR_URL,
    "author_same_as": "https://github.com/sebastienrousseau",
    "licence_note": COPYRIGHT_LICENCE,
}

THEME = ROOT / "themes/opensource/_layouts"
OURS = ROOT / "layouts"
SHEETS = ("dot-colours.css", "dot-docs.css")
# What the theme's home page has and this project has not: named people and
# sponsors, and an OpenPGP signature beside each file.
NOT_OURS = (
    (r'\s*<div class="os-people reveal">.*?</ul>.*?</div>', "", 1),
    (r'\s*<section class="[^"]*" id="sponsors".*?</section>', "", 1),
    (r'<span class="os-sig">\.sha256</span><span class="os-sig">\.asc</span>', '<span class="os-sig">.sigstore.json</span>', 3),
    (r"(</span></span>) dist/</div>", r"\1 Release files</div>", 1),
)


def home_layout() -> str:
    """The theme's home page without what this project has not."""
    home = (THEME / "index.html").read_text(encoding="utf-8")
    for pattern, new, times in NOT_OURS:
        home, found = re.subn(pattern, new, home, flags=re.DOTALL)
        if found != times:
            raise SystemExit(f"build-site: the theme's home page changed: {pattern} is there {found} times, not {times}")
    return home


def layouts(out: Path) -> None:
    """The theme as published, then ours: icons, colours and the home page."""
    shutil.copytree(THEME, out)
    shutil.copytree(OURS, out, dirs_exist_ok=True, ignore=shutil.ignore_patterns(*SHEETS))
    with (out / "styles.css").open("a", encoding="utf-8") as sheet:
        for name in SHEETS:
            sheet.write("\n" + (OURS / name).read_text(encoding="utf-8"))
    (out / "home.html").write_text(home_layout(), encoding="utf-8")


FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
HREF = re.compile(r'(?:href|src)="([^"]+)"')
ALLOWED_EXTERNAL = (
    "https://github.com/sebastienrousseau/",
    "https://doc.dotfiles.io/",
    "https://static-site-generator.com/",
    "https://themes.static-site-generator.com/",
    "https://skeletonic.com/",
    "https://www.cloudflare.com/privacypolicy/",
    "https://dotfiles.io/",
    AUTHOR_URL,
)


def parse_front(text: str) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        return {}, text
    fields = {}
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        fields[key.strip()] = json.loads(value) if value.startswith('"') else value
    return fields, text[m.end():]


QUESTION = re.compile(r'<details class="faq-item"><summary>(.*?)</summary><div class="faq-answer">(.*?)</div></details>', re.DOTALL)


def questions(body: str) -> str:
    """The questions of a page as structured data, from the page's own words."""
    asked = [[html.unescape(re.sub(r"<[^>]+>", "", part)) for part in found] for found in QUESTION.findall(body)]
    if not asked:
        return ""
    entries = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in asked]
    data = {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{SITE_URL}#questions", "mainEntity": entries}
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return f'\n<script type="application/ld+json">{text}</script>\n'


def prepare(content_out: Path) -> None:
    for src in sorted((ROOT / "content").glob("*.md")):
        fields, body = parse_front(src.read_text(encoding="utf-8"))
        merged = {**SITE, **fields}
        merged.setdefault("headline", merged.get("title", ""))
        front = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in merged.items())
        (content_out / src.name).write_text(f"---\n{front}---\n{body}{questions(body)}", encoding="utf-8")


SRI = re.compile(r'(?:href|src)="/([^"]+)" integrity="sha(256|384|512)-([^"]+)"')


def check(site: Path) -> list[str]:
    problems = []
    for page in sorted(site.rglob("*.html")):
        rel = page.relative_to(site).as_posix()
        # Recompute every integrity hash: ssg 0.0.63's own audit reports
        # mismatches the files contradict, so the build checks the real ones.
        for path, alg, want in SRI.findall(page.read_text(encoding="utf-8")):
            target = site / path
            got = base64.b64encode(hashlib.new(f"sha{alg}", target.read_bytes()).digest()).decode() if target.is_file() else ""
            if got != want:
                problems.append(f"{rel}: integrity mismatch for /{path}")
        for ref in HREF.findall(page.read_text(encoding="utf-8")):
            if ref.startswith(("#", "mailto:", "data:")):
                continue
            if ref.startswith("//"):
                ref = "https:" + ref
            if ref.startswith(("http://", "https://")):
                if not ref.startswith(ALLOWED_EXTERNAL):
                    problems.append(f"{rel}: unexpected external reference {ref}")
                continue
            path = ref.split("#", 1)[0].split("?", 1)[0]
            target = site / path.lstrip("/") if path.startswith("/") else page.parent / path
            if path.endswith("/") or path == "":
                target = target / "index.html"
            if not target.exists():
                problems.append(f"{rel}: broken link {ref}")
    return problems


def write_sitemap(out: Path) -> None:
    base = SITE_URL.rstrip("/")
    urls = sorted(
        f"{base}/" if p.parent == out else f"{base}/{p.parent.relative_to(out).as_posix()}/"
        for p in out.rglob("index.html")
        if not {"_csp", "404", "offline", "thanks"} & set(p.relative_to(out).parts)
    )
    items = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <changefreq>weekly</changefreq>\n  </url>"
        for u in urls
    )
    (out / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{items}\n</urlset>\n',
        encoding="utf-8",
    )


NOT_FOUND = SITE_URL + "404/"
ROBOTS_META = re.compile(r'<meta name="robots" content="[^"]*"\s*/?>')
CANONICAL = re.compile(r'<link rel="canonical" href="([^"]+)"')
NOINDEX = re.compile(r'<meta name="robots" content="[^"]*\bnoindex')
HREFLANG = re.compile(r'<link\b[^>]*\bhreflang="[^"]*"[^>]*\bhref="([^"]+)"')
FEED_BLOCKS = {"atom.xml": r"\s*<entry>.*?</entry>", "rss.xml": r"\s*<item>.*?</item>"}


def move_404(out: Path) -> None:
    """Publish the not-found page as /404.html.

    ssg writes content/404.md to /404/index.html, a URL that answers 200
    (a soft 404 to a crawler). Workers static assets serve /404.html for
    every missing path (not_found_handling: 404-page in worker/wrangler.jsonc)
    and worker/not-found.js gives /404 itself a 404 status. The page is
    marked noindex and names /404.html as its URL.
    """
    page = out / "404" / "index.html"
    text = page.read_text(encoding="utf-8").replace(NOT_FOUND, SITE_URL + "404.html")
    (out / "404.html").write_text(
        ROBOTS_META.sub('<meta name="robots" content="noindex">', text, count=1), encoding="utf-8"
    )
    shutil.rmtree(page.parent)


def drop_from_feeds(out: Path, url: str) -> None:
    for name, block in FEED_BLOCKS.items():
        feed = out / name
        text = feed.read_text(encoding="utf-8")
        kept = re.sub(block, lambda m: "" if url in m.group(0) else m.group(0), text, flags=re.DOTALL)
        feed.write_text(kept, encoding="utf-8")
    feed = out / "feed.json"
    data = json.loads(feed.read_text(encoding="utf-8"))
    data["items"] = [i for i in data.get("items", []) if url not in (i.get("url"), i.get("id"))]
    feed.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def search_engine_files(out: Path) -> None:
    """The not-found page, feeds without it, one sitemap and one robots.txt.

    ssg also writes a sitemap.xml, news-sitemap.xml and robots.txt beside
    every page; crawlers read only the root robots.txt, which names only
    /sitemap.xml, so the rest (and the news sitemap: this is not a news
    site) go.
    """
    move_404(out)
    drop_from_feeds(out, NOT_FOUND)
    for name in ("sitemap.xml", "news-sitemap.xml", "robots.txt"):
        for found in out.rglob(name):
            if found.parent != out or name == "news-sitemap.xml":
                found.unlink()
    write_sitemap(out)


def page_for(site: Path, url: str) -> Path | None:
    if not url.startswith(SITE_URL):
        return None
    path = url[len(SITE_URL):].split("#", 1)[0]
    target = site / path / "index.html" if path == "" or path.endswith("/") else site / path
    return target if target.is_file() else None


def sitemap_problems(site: Path) -> list[str]:
    """Every sitemap URL is a page, not noindex, whose canonical is that URL."""
    problems = []
    for url in re.findall(r"<loc>([^<]+)</loc>", (site / "sitemap.xml").read_text(encoding="utf-8")):
        page = page_for(site, url)
        text = page.read_text(encoding="utf-8") if page else ""
        canonical = CANONICAL.search(text)
        if NOINDEX.search(text) or not canonical or canonical.group(1) != url:
            problems.append(f"sitemap.xml: {url} is not an indexable page with that canonical URL")
    return problems


def check_seo(site: Path) -> list[str]:
    """The sitemap, hreflang alternates and feeds name only real pages."""
    problems = sitemap_problems(site)
    for page in site.rglob("*.html"):
        refs = HREFLANG.findall(page.read_text(encoding="utf-8"))
        rel = page.relative_to(site).as_posix()
        problems += [f"{rel}: hreflang alternate {r} is not a page" for r in refs if not page_for(site, r)]
    for name in ("atom.xml", "rss.xml", "feed.json"):
        urls = re.findall(re.escape(SITE_URL) + r'[^"<\s]*', (site / name).read_text(encoding="utf-8"))
        problems += [f"{name}: {u} is not a page" for u in urls if not page_for(site, u)]
    not_found = site / "404.html"
    if not not_found.is_file() or not NOINDEX.search(not_found.read_text(encoding="utf-8")):
        problems.append("404.html: missing, or not marked noindex")
    return problems


def write_config(work: Path) -> Path:
    config = work / "ssg.toml"
    config.write_text(
        f'site_name = ".dotfiles"\n'
        f'site_title = ".dotfiles"\n'
        f'site_description = "{TAGLINE}"\n'
        f'base_url = "{SITE_URL}"\n'
        f'language = "en-GB"\n'
        f'content_dir = "{work / "content"}"\n'
        f'template_dir = "{work / "layouts"}"\n'
        f'output_dir = "{work / "out"}"\n',
        encoding="utf-8",
    )
    return config


def sbom_component() -> dict:
    """The CycloneDX metadata component for this release of the site."""
    version = RELEASE.removeprefix("v")
    return {
        "bom-ref": f"dotfiles.io@{version}",
        "description": "Static product website for dotfiles.io generated by SSG.",
        "name": "dotfiles.io",
        "type": "application",
        "version": version,
    }


def name_sbom(out: Path) -> list[str]:
    """Name the site in ssg's CycloneDX SBOM, which calls it "static-site"
    with no version, so the SBOM attached to a release says which site and
    release it describes."""
    sbom = out / "sbom.cdx.json"
    if not sbom.is_file():
        return ["sbom.cdx.json: missing from ssg's output"]
    bom = json.loads(sbom.read_text(encoding="utf-8"))
    bom.setdefault("metadata", {})["component"] = sbom_component()
    sbom.write_text(json.dumps(bom, indent=2, sort_keys=True), encoding="utf-8")
    return []


def finish(out: Path) -> list[str]:
    """Post-process ssg's output in place and return what the checks find."""
    shutil.copy2(OURS / "favicon.ico", out / "favicon.ico")
    # Build-only files ssg leaves in its output, and the CNAME it writes
    # (only GitHub Pages read it).
    for extra in (".meta", ".ssg", ".ssg-cache", ".ssg-plugin-cache.json", "CNAME"):
        path = out / extra
        if path.is_dir():
            shutil.rmtree(path)
        elif path.exists():
            path.unlink()
    search_engine_files(out)
    # ssg injects a code-highlighting sheet whose colours follow
    # prefers-color-scheme rather than the theme's toggle; the theme styles
    # code itself, so drop it as the doc.dotfiles.io build does.
    for css in out.glob("highlight*.css"):
        css.unlink()
    for page in out.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        stripped = re.sub(r'\s*<link rel="stylesheet" href="/highlight\.css">', "", text)
        if stripped != text:
            page.write_text(stripped, encoding="utf-8")
    return name_sbom(out) + check(out) + check_seo(out) + check_pages(out)


def check_pages(out: Path) -> list[str]:
    """What scripts/check-pages.py finds: titles, headings, data, images."""
    judged = subprocess.run([sys.executable, ROOT / "scripts/check-pages.py", out], capture_output=True, text=True, check=False)
    return judged.stderr.splitlines() if judged.returncode else []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--serve", type=int, metavar="PORT")
    args = ap.parse_args()
    ssg = os.environ.get("SSG", "ssg")
    if not shutil.which(ssg):
        print("build-site: ssg not found (cargo install ssg --locked, or set SSG=)", file=sys.stderr)
        return 127
    out = Path(args.out).resolve()
    with tempfile.TemporaryDirectory(prefix="dotfiles-io.") as work:
        work_p = Path(work)
        (work_p / "content").mkdir()
        prepare(work_p / "content")
        layouts(work_p / "layouts")
        subprocess.run([ssg, "build", "-f", str(write_config(work_p)), "--quiet"], check=True)
        problems = finish(work_p / "out")
        for p in problems:
            print(f"build-site: {p}", file=sys.stderr)
        if problems:
            return 1
        if out.exists():
            shutil.rmtree(out)
        shutil.move(str(work_p / "out"), out)
    print(f"build-site: built into {out}; internal links, external origins, SRI hashes, sitemap and feeds checked")
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
        print(f"serving http://127.0.0.1:{args.serve}/ (Ctrl-C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", args.serve), handler).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
