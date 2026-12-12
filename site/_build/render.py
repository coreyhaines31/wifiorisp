#!/usr/bin/env python3
"""Renders the guide and alternative pages from guides.py and alternatives.py,
plus sitemap.xml and the homepage footer links.

    python3 site/_build/render.py
"""
import html
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from alternatives import ALTERNATIVES, HUB  # noqa: E402
from guides import GUIDES  # noqa: E402
import cities  # noqa: E402
import about  # noqa: E402
import demo  # noqa: E402
import pseo  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
SITE = "https://wifiorisp.com"
DOWNLOAD = "https://github.com/coreyhaines31/wifiorisp/releases/latest"
REPO = "https://github.com/coreyhaines31/wifiorisp"
UPDATED = "2026-10-06"
UPDATED_TEXT = "October 6, 2026"
AUTHOR = {"@type": "Person", "@id": "https://corey.co/#person", "name": "Corey Haines", "url": "https://corey.co"}
HEAD_ASSETS = '''  <meta name="theme-color" content="#e2e3e2" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#131314" media="(prefers-color-scheme: dark)">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="preload" href="/fonts/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/barlow-semi-condensed-600.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/barlow-semi-condensed-300.woff2" as="font" type="font/woff2" crossorigin>
  <style>
    @font-face {font-family: "Barlow"; font-style: normal; font-weight: 400; font-display: optional; src: url(/fonts/barlow-400.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
    @font-face {font-family: "Barlow"; font-style: normal; font-weight: 500; font-display: optional; src: url(/fonts/barlow-500.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
    @font-face {font-family: "Barlow"; font-style: normal; font-weight: 600; font-display: optional; src: url(/fonts/barlow-600.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
    @font-face {font-family: "Barlow Semi Condensed"; font-style: normal; font-weight: 300; font-display: optional; src: url(/fonts/barlow-semi-condensed-300.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
    @font-face {font-family: "Barlow Semi Condensed"; font-style: normal; font-weight: 600; font-display: optional; src: url(/fonts/barlow-semi-condensed-600.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
    @font-face {font-family: "Barlow Semi Condensed"; font-style: normal; font-weight: 700; font-display: optional; src: url(/fonts/barlow-semi-condensed-700.woff2) format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD;}
  </style>
  <link rel="stylesheet" href="/brushed.css">
  <link rel="stylesheet" href="/site.css">'''
SITE_CSS = '<link rel="stylesheet" href="/site.css">'
FAMILY = [
    ("fuel", "Fuel Gauge", "https://fuelgauge.app"),
    ("spare", "Spare", "https://spareformac.com"),
    ("disk", "Disk Forecast", "https://diskforecast.com"),
    ("oil", "Midnight Oil", "https://midnightoil.app"),
    ("wifi", "WiFi or ISP", "https://wifiorisp.com"),
    ("green", "Green Room", "https://greenroomformac.com"),
    ("hand", "On Hand", "https://onhandformac.com"),
    ("coat", "Coat Check", "https://coatcheckformac.com"),
    ("kill", "Kill Cord", "https://killcord.app"),
    ("exhibit", "Exhibit A", "https://exhibitaformac.com"),
]
DOWNLOAD_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/></svg>'


def esc(text):
    return html.escape(text, quote=True)


def head(title, description, path, scripts="", styles=""):
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{SITE}{path}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:image" content="{SITE}/images/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:url" content="{SITE}{path}">
{HEAD_ASSETS.replace(SITE_CSS, styles + SITE_CSS)}
  <script async src="https://tracerkit.com/t.js" data-key="tk_IQBbD-xkICMsq6qz"></script>
  <script src="https://ingest.getuserproof.com/sdk.js" data-site="85ab0b80-0bac-48ac-8103-d814a50d5ffc" defer></script>{scripts}
</head>
<body class="bx">
{header()}'''


def header():
    """Skip link and the brushed nav bar, shared by every page except the homepage hero."""
    return f'''  <a class="skip" href="#main">Skip to content</a>
  <header class="site-head bx-hero">
{nav()}  </header>
'''


def nav(home=False):
    how = "#how" if home else "/#how"
    return f'''    <div class="bx-wrap bx-nav">
      <a class="bx-brand" href="/"><img src="/images/icon-64.webp" srcset="/images/icon-32.webp 1x, /images/icon-64.webp 2x, /images/icon-96.webp 3x" alt="" width="32" height="32"> WiFi or ISP</a>
      <nav aria-label="Main">
        <a href="{how}">How it works</a>
        <a href="/demo">Live demo</a>
        <a href="/internet-providers">Providers near you</a>
        <a href="/bufferbloat-test">Bufferbloat test</a>
        <a href="/help">Help</a>
        <a href="{REPO}">GitHub</a>
        <a class="bx-btn" href="{DOWNLOAD}">Download</a>
      </nav>
    </div>
'''


def family():
    """The family footer: the ten free Mac apps, this one marked current."""
    current = ' aria-current="page"'
    items = "".join(
        f'<li><a href="{url}"{current if key == "wifi" else ""}>'
        f'<img src="/images/family/{key}.webp" alt="" width="56" height="56" loading="lazy">{name}</a></li>'
        for key, name, url in FAMILY)
    return f'''    <div class="bx-family">
      <div class="bx-wrap">
        <p class="bx-eyebrow">More free Mac apps by Corey</p>
        <ul>{items}</ul>
      </div>
    </div>
'''


def footer_links():
    """Every guide and alternative page, linked from every footer."""
    guides = "".join(f'<a href="/{g["slug"]}">{esc(g["link"])}</a>' for g in GUIDES)
    alts = "".join(f'<a href="/alternatives/{a["slug"]}">{esc(a["competitor"])} alternative</a>' for a in ALTERNATIVES)
    hubs = ('<a href="/slow-internet">Slow internet by provider</a><a href="/router-login">Router login guides</a>'
            '<a href="/routers">Router picks by need</a><a href="/affiliate-disclosure">Affiliate disclosure</a>')
    return (f'      <nav class="footer-links" aria-label="Guides">{guides}{hubs}</nav>\n'
            f'      <nav class="footer-links" aria-label="Alternatives"><a href="/alternatives/">Alternatives</a>{alts}</nav>\n')


def footer_maker():
    """Links back to Corey's site, the rest of his projects, and this site's About page."""
    return ('      <nav class="footer-links" aria-label="Built by Corey Haines"><a href="https://corey.co/">Built by Corey Haines</a>'
            '<a href="https://corey.co/projects#mac-apps">More of my projects</a><a href="/about">About</a></nav>\n')


def footer_body():
    return f'''  <footer>
{family()}    <div class="bx-footer">
      <div class="bx-wrap">
{footer_links()}{footer_maker()}      <span>© 2026 Corey Haines · Source available under <a href="{REPO}/blob/main/LICENSE">FSL-1.1-MIT</a></span>
      <span><a href="{REPO}">GitHub</a> · <a href="{REPO}/issues">Report a bug</a></span>
      </div>
    </div>
  </footer>
'''


def footer():
    return footer_body() + """</body>
</html>
"""


def cta(text):
    return f'''    <section class="cta">
      <div class="wrap">
        <img src="/images/icon-192.webp" srcset="/images/icon-96.webp 1x, /images/icon-192.webp 2x, /images/icon-288.webp 3x" alt="" width="96" height="96">
        <h2>{text}</h2>
        <p class="cta-sub">WiFi or ISP is a free Mac menu bar app. It times your router and the internet at the same moment, says which side is slow, and keeps a log you can send your ISP.</p>
        <div class="actions center">
          <a class="bx-btn" href="{DOWNLOAD}">{DOWNLOAD_ICON}Download free</a>
        </div>
        <p class="fineprint"><code>brew install --cask coreyhaines31/tap/wifiorisp</code></p>
      </div>
    </section>
'''


def faq(items, width="narrow"):
    if not items:
        return ""
    rows = "\n".join(f"        <details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in items)
    return f'''    <section class="faq">
      <div class="wrap {width}">
        <h2>Questions</h2>
{rows}
      </div>
    </section>
'''


def structured_data(page, path):
    """Article plus FAQ schema, as JSON-LD."""
    if page.get("schema") == "WebApplication":
        graph = [{
            "@type": "WebApplication",
            "name": html.unescape(page["title"]),
            "description": page["description"],
            "url": f"{SITE}{path}",
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Any",
            "browserRequirements": "Requires JavaScript",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "author": AUTHOR,
        }]
    else:
        graph = [{
            "@type": "Article",
            "headline": html.unescape(page["title"]),
            "description": page["description"],
            "url": f"{SITE}{path}",
            "dateModified": page.get("updated", UPDATED),
            "author": AUTHOR,
            "publisher": {"@type": "Organization", "name": "WiFi or ISP", "logo": f"{SITE}/images/icon.png"},
        }]
    if page.get("faqs"):
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in page["faqs"]],
        })
    # "</" would end the script tag early if any text ever contained it.
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f'\n  <script type="application/ld+json">{data}</script>'


def sub_hero(page, tldr):
    return f'''    <section class="sub-hero">
      <div class="wrap narrow">
        <p class="eyebrow">{esc(page["eyebrow"])}</p>
        <h1>{page["h1"]}</h1>
        <p class="lede">{page["lede"]}</p>
        <p class="byline">By <a href="https://corey.co">Corey Haines</a>, maker of WiFi or ISP · Updated {page.get("updated_text", UPDATED_TEXT)}</p>
        {tldr}
      </div>
    </section>
'''


def article(page, path):
    tldr = f'<div class="tldr"><h2>The short answer</h2><p>{page["tldr"]}</p></div>' if page.get("tldr") else ""
    scripts = page.get("scripts", "") + structured_data(page, path)
    return (head(page["title"], page["description"], path, scripts, page.get("styles", ""))
            + f'''  <main id="main">
{page.get("hero") or sub_hero(page, tldr)}{page.get("widget", "")}    <section class="article">
      <div class="wrap narrow prose">
{page["body"]}
      </div>
    </section>
{faq(page.get("faqs", []))}{cta(page["cta"])}  </main>
''' + footer())


def data_page(page):
    """A city or state page: breadcrumbs, FAQ, and the FCC data it's built from, in schema."""
    path = page["path"]
    graph = [{
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": label, "item": f"{SITE}{href or path}"}
                            for i, (label, href) in enumerate(page["crumbs"])],
    }, {
        "@type": "Dataset",
        "name": html.unescape(page["title"]),
        "description": page["description"],
        "url": f"{SITE}{path}",
        "temporalCoverage": page["vintage"],
        "creator": {"@type": "Organization", "name": "Federal Communications Commission", "url": "https://broadbandmap.fcc.gov"},
        "isAccessibleForFree": True,
    }]
    if page["faqs"]:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in page["faqs"]],
        })
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    scripts = f'\n  <script type="application/ld+json">{data}</script>'
    faq_html = faq([(q, esc(a)) for q, a in page["faqs"]], width="data-prose")
    return (head(page["title"], page["description"], path, scripts)
            + f"  <main id=\"main\">\n{page['main']}{faq_html}{cta('Know whether it’s the provider before you switch.')}  </main>\n"
            + footer())


def table(rows, competitor):
    body = "\n".join(
        f"            <tr><td>{esc(label)}</td><td>{ours}</td><td>{theirs}</td></tr>" for label, ours, theirs in rows)
    return f'''        <div class="table-wrap"><table class="compare">
          <thead><tr><th></th><th>WiFi or ISP</th><th>{esc(competitor)}</th></tr></thead>
          <tbody>
{body}
          </tbody>
        </table></div>'''


def alternative_page(alt):
    page = dict(alt)
    page["body"] = alt["body"].replace("{{TABLE}}", table(alt["table"], alt["competitor"]))
    return article(page, f'/alternatives/{alt["slug"]}')


def hub_page():
    cards = "\n".join(
        f'          <a href="/alternatives/{a["slug"]}"><b>{esc(a["competitor"])}</b><span>{esc(a["card"])}</span></a>'
        for a in ALTERNATIVES)
    page = dict(HUB)
    page["body"] = HUB["body"].replace("{{CARDS}}", f'        <div class="related">\n{cards}\n        </div>')
    return article(page, "/alternatives/")


def demo_page():
    page = dict(demo.PAGE)
    page["hero"] = demo.hero(DOWNLOAD, "brew install --cask coreyhaines31/tap/wifiorisp")
    page["styles"] = '<link rel="stylesheet" href="/popover.css">\n  '
    page["scripts"] = '\n  <script src="/demo.js" defer></script>'
    return page


def write(relative, content):
    path = os.path.join(ROOT, relative)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


def update_homepage_footer():
    """The homepage is hand-written; keep its footer links between the markers in sync."""
    path = os.path.join(ROOT, "index.html")
    with open(path) as f:
        page = f.read()
    start, end = "<!-- links -->\n", "<!-- /links -->"
    i, j = page.index(start) + len(start), page.index(end)
    with open(path, "w") as f:
        f.write(page[:i] + footer_links() + footer_maker() + "      " + page[j:])


def sitemap(paths, lastmod=UPDATED):
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{lastmod}</lastmod></url>" for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'


def sitemap_index(names):
    maps = "\n".join(f"  <sitemap><loc>{SITE}/{name}</loc></sitemap>" for name in names)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f'{maps}\n</sitemapindex>\n')


def main():
    paths = ["/", "/demo"]
    write("demo.html", article(demo_page(), "/demo"))
    fills = {"{{CHANNEL_BRANDS}}": pseo.channel_brands(), "{{RESTART_BRANDS}}": pseo.restart_brands(),
             "{{STATE_LINKS}}": cities.state_links()}
    for guide in GUIDES:
        page = dict(guide)
        for marker, content in fills.items():
            page["body"] = page["body"].replace(marker, content)
        write(f'{guide["slug"]}.html', article(page, f'/{guide["slug"]}'))
        paths.append(f'/{guide["slug"]}')
    for page in pseo.pages():
        write(f'{page["slug"]}.html', article(page, f'/{page["slug"]}'))
        paths.append(f'/{page["slug"]}')
    for alt in ALTERNATIVES:
        write(f'alternatives/{alt["slug"]}.html', alternative_page(alt))
        paths.append(f'/alternatives/{alt["slug"]}')
    write("about.html", article(dict(about.PAGE), "/about"))
    paths.append("/about")
    write("alternatives/index.html", hub_page())
    paths.append("/alternatives/")
    # City and state pages are generated fresh each time, so stale ones never linger.
    shutil.rmtree(os.path.join(ROOT, "internet-providers"), ignore_errors=True)
    data_pages = cities.pages()
    for page in data_pages:
        write(f'{page["path"].lstrip("/")}.html', data_page(page))
    write("sitemap-pages.xml", sitemap(paths))
    names = ["sitemap-pages.xml"]
    if data_pages:
        write("sitemap-cities.xml", sitemap([p["path"] for p in data_pages], data_pages[0]["vintage"]))
        names.append("sitemap-cities.xml")
    write("sitemap.xml", sitemap_index(names))
    paths += [p["path"] for p in data_pages]
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    update_homepage_footer()
    print(f"Rendered {len(paths) - 1} pages")


if __name__ == "__main__":
    main()
