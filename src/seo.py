#!/usr/bin/env python3
# Shared robots / sitemap / Open Graph / JSON-LD helpers. No invented numbers.
# Builders import these so every public page speaks with one voice.
from datetime import datetime as _dt

# Search engines and citation-oriented fetchers stay open.
# Training / bulk scrapers are asked not to vacuum the site; HTML + llms.txt
# remain the citation path. Do not noindex the whole site.
SEARCH_BOTS = (
    "Googlebot",
    "Bingbot",
    "Applebot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "PerplexityBot",
)

# Known training / bulk crawlers. Hypothesis: disallow their vacuum, keep search.
TRAINING_BOTS = (
    "GPTBot",
    "Google-Extended",
    "ClaudeBot",
    "anthropic-ai",
    "Applebot-Extended",
    "CCBot",
    "Bytespider",
    "Amazonbot",
    "meta-externalagent",
    "FacebookBot",
    "cohere-ai",
    "Diffbot",
    "YouBot",
)

# Large public JSON already on the site; do not add a new dump. Training bots
# are pointed at HTML / llms.txt instead of the bulk files.
BULK_PATHS = (
    "/data.json",
    "/silicon-history.json",
    "/rank-history.json",
    "/campuses.json",
    "/capacity.json",
    "/hyperscalers.json",
    "/neoclouds.json",
    "/inference.json",
    "/wire.json",
    "/silicon.json",
)

# Source, reference, and inbox paths. Disallowed for every user-agent.
# These are not a substitute for noindex; _headers also sends noindex.
PRIVATE_PATHS = (
    "/src/",
    "/_redesign_ref/",
    "/wire-inbox.json",
)

# Same sentence the homepage Dataset JSON-LD uses. One statement, no second licence.
LICENSE_LINE = "CC BY 4.0 with attribution to compute.world."
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"

SITE = "https://compute.world"


def _disallow(lines, paths):
    for path in paths:
        lines.append(f"Disallow: {path}")


def robots_txt():
    lines = [
        "# compute.world robots. Search (Google, Bing, Apple, OAI-SearchBot) is welcome.",
        "# Training / bulk scrapers: use /llms.txt and cite; do not vacuum JSON dumps.",
        "# The site is indexed. This file does not noindex anything.",
        "# /src/, /_redesign_ref/, and /wire-inbox.json are disallowed for every user-agent.",
        "",
        "User-agent: *",
        "Allow: /",
        "Allow: /llms.txt",
        "Allow: /agents",
    ]
    _disallow(lines, PRIVATE_PATHS)
    lines.append("")
    for bot in SEARCH_BOTS:
        lines.append(f"User-agent: {bot}")
        lines.append("Allow: /")
        _disallow(lines, PRIVATE_PATHS)
        lines.append("")
    for bot in TRAINING_BOTS:
        lines.append(f"User-agent: {bot}")
        lines.append("Allow: /llms.txt")
        lines.append("Allow: /agents")
        _disallow(lines, BULK_PATHS)
        _disallow(lines, PRIVATE_PATHS)
        lines.append("")
    lines.append(f"Sitemap: {SITE}/sitemap.xml")
    lines.append("")
    return "\n".join(lines)


def robots_crawler_note():
    """Restate robots.txt disallows. Does not claim any crawler is admitted."""
    private = ", ".join(PRIVATE_PATHS)
    bulk = ", ".join(BULK_PATHS)
    return (
        f"robots.txt disallows {private} on every user-agent group. "
        f"The named training and bulk crawlers are also disallowed from {bulk}. "
        "This file does not say that any crawler is admitted."
    )


# Pages 308s /page.html to /page. Sitemap locs are that 200 URL.
# JSON dumps, XML feeds, llms.txt, and the noindex embed are not index pages.
_SITEMAP_DROP_SUFFIX = (".json", ".xml", ".txt")
_SITEMAP_SKIP = {"/embed"}


def public_path(loc):
    """Path of the URL Pages serves at 200. Strips a .html Pages redirects away."""
    path = (loc or "").strip()
    if path.startswith(SITE):
        path = path[len(SITE):] or "/"
    if not path.startswith("/"):
        path = "/" + path
    path = path.split("?", 1)[0].split("#", 1)[0]
    if path.endswith(".html"):
        path = path[:-5] or "/"
    if path == "/index":
        path = "/"
    return path


def public_loc(loc):
    """Absolute 200 URL. Homepage keeps the trailing slash (https://compute.world/)."""
    return SITE + public_path(loc)


def sitemap_entries(urls):
    """One loc per indexable HTML page. Drops dumps, feeds, and /embed."""
    seen = set()
    out = []
    for url in urls:
        path = public_path(url.get("loc") or "")
        if not path or path.endswith(_SITEMAP_DROP_SUFFIX) or path in _SITEMAP_SKIP:
            continue
        loc = SITE + path
        if loc in seen:
            continue
        seen.add(loc)
        out.append({**url, "loc": loc})
    return out


def sitemap_xml(urls):
    """urls: list of dicts with loc, optional lastmod, changefreq, priority."""
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in sitemap_entries(urls):
        parts.append("<url>")
        parts.append(f"<loc>{u['loc']}</loc>")
        if u.get("lastmod"):
            parts.append(f"<lastmod>{u['lastmod']}</lastmod>")
        if u.get("changefreq"):
            parts.append(f"<changefreq>{u['changefreq']}</changefreq>")
        if u.get("priority"):
            parts.append(f"<priority>{u['priority']}</priority>")
        parts.append("</url>")
    parts.append("</urlset>")
    parts.append("")
    return "\n".join(parts)


# lastmod below is a fallback for a missing artifact. src/build_sitemap.py
# overwrites it from JSON updated/snapshot/as_of and HTML "Updated" lines.
# Country and chip profiles are appended by build_desk (trailing-slash URLs).
DEFAULT_SITEMAP = [
    {"loc": f"{SITE}/", "lastmod": "2026-08-18", "changefreq": "weekly"},
    {"loc": f"{SITE}/silicon", "lastmod": "2026-08-18", "changefreq": "weekly"},
    {"loc": f"{SITE}/inference", "lastmod": "2026-08-19", "changefreq": "weekly"},
    {"loc": f"{SITE}/neoclouds", "lastmod": "2026-08-19", "changefreq": "weekly"},
    {"loc": f"{SITE}/hyperscalers", "lastmod": "2026-08-19", "changefreq": "weekly"},
    {"loc": f"{SITE}/data-centers", "lastmod": "2026-08-22", "changefreq": "monthly"},
    {"loc": f"{SITE}/campuses", "lastmod": "2026-08-22", "changefreq": "weekly"},
    {"loc": f"{SITE}/capacity", "lastmod": "2026-09-18", "changefreq": "weekly"},
    {"loc": f"{SITE}/physical-stack", "lastmod": "2026-09-14", "changefreq": "monthly"},
    {"loc": f"{SITE}/brief", "lastmod": "2026-08-18", "changefreq": "daily"},
    {"loc": f"{SITE}/wire", "lastmod": "2026-08-18", "changefreq": "weekly"},
    {"loc": f"{SITE}/agents", "lastmod": "2026-08-18", "changefreq": "weekly"},
    {"loc": f"{SITE}/contact", "lastmod": "2026-08-22", "changefreq": "monthly"},
]


def og_block(title, description, url, image, og_type="website", image_alt=""):
    img = image if image.startswith("http") else f"{SITE}/{image.lstrip('/')}"
    alt = image_alt or title
    return (
        f'<meta property="og:site_name" content="compute.world">\n'
        f'<meta property="og:type" content="{og_type}">\n'
        f'<meta property="og:title" content="{title}">\n'
        f'<meta property="og:description" content="{description}">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta property="og:image" content="{img}">\n'
        f'<meta property="og:image:width" content="1200">\n'
        f'<meta property="og:image:height" content="630">\n'
        f'<meta property="og:image:alt" content="{alt}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{title}">\n'
        f'<meta name="twitter:description" content="{description}">\n'
        f'<meta name="twitter:image" content="{img}">\n'
        f'<meta name="author" content="Pukar C. Hamal">\n'
        f'<meta name="citation_title" content="{title}">\n'
        f'<meta name="citation_author" content="Pukar C. Hamal">\n'
        f'<meta name="citation_publisher" content="compute.world">\n'
        f'<meta name="dc.creator" content="Pukar C. Hamal">\n'
        f'<meta name="dc.publisher" content="compute.world">\n'
        f'<meta name="dc.identifier" content="{url}">\n'
        f'<meta name="dc.rights" content="CC BY 4.0">\n'
        f'<link rel="cite-as" href="{url}">'
    )


def breadcrumb_ld(items):
    """items: list of (name, url)."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def nice_day(iso, kind="long"):
    """Format YYYY-MM-DD. kind=long -> '19 August 2026'; short -> '19 Aug 2026'."""
    if not iso:
        return ""
    s = str(iso)[:10]
    try:
        d = _dt.strptime(s, "%Y-%m-%d")
    except ValueError:
        return s
    if kind == "short":
        return f"{d.day} {d.strftime('%b %Y')}"
    return f"{d.day} {d.strftime('%B %Y')}"


def person_author():
    # Same facts only: name, desk URL, personal site. No email (Turnstile-gated).
    return {
        "@type": "Person",
        "name": "Pukar C. Hamal",
        "url": f"{SITE}/contact",
        "sameAs": ["https://pukarhamal.com/"],
    }


def org_publisher():
    return {
        "@type": "Organization",
        "@id": f"{SITE}/#org",
        "name": "compute.world",
        "alternateName": ["Compute World", "The World's Compute & Silicon Index"],
        "url": SITE,
        "founder": person_author(),
        "description": (
            "Pukar C. Hamal's public compute desk: the world's compute & silicon index "
            "(CNW™ + Silicon Tape). Companies inquire via https://compute.world/contact."
        ),
        "sameAs": ["https://github.com/pchamal/compute-world"],
    }
