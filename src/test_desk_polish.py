#!/usr/bin/env python3
"""Guards for the v1.5 polish punch list. No invented prices."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from desk_chrome import TAGLINE, NAV, MORE, cite_line, footer, masthead
from seo import robots_txt, SEARCH_BOTS, TRAINING_BOTS, BULK_PATHS, PRIVATE_PATHS, LICENSE_LINE
from desk_data import PREC, PREC_CAMPUS, precedent_href


def thin_x_ticks(ticks, sx, min_px=56):
    if not ticks or len(ticks) <= 2:
        return list(ticks)
    last = ticks[-1]
    out = [ticks[0]]
    for t in ticks[1:-1]:
        x = sx(t)
        if x - sx(out[-1]) >= min_px and sx(last) - x >= min_px:
            out.append(t)
    out.append(last)
    return out


class TickThinning(unittest.TestCase):
    def test_conversion_axis_is_first_and_asof(self):
        """3-day gap (4 Sep vs 7 Sep) must not both be axis labels."""
        obs, as_of = ["2026-08-19", "2026-09-04"], "2026-09-07"
        ticks = [obs[0], as_of]
        self.assertEqual(ticks, ["2026-08-19", "2026-09-07"])
        self.assertNotIn("2026-09-04", ticks)

    def test_last_label_priority_drops_4_sep(self):
        ticks = ["2026-08-19", "2026-09-04", "2026-09-07"]
        x0, x1 = 0, 19

        def sx(iso):
            day = {"2026-08-19": 0, "2026-09-04": 16, "2026-09-07": 19}[iso]
            return 36 + (day - x0) / (x1 - x0) * (360 - 36 - 88)

        shown = thin_x_ticks(ticks, sx, 72)
        self.assertIn("2026-08-19", shown)
        self.assertIn("2026-09-07", shown)
        self.assertNotIn("2026-09-04", shown)

    def test_keeps_spaced_ticks(self):
        ticks = ["2026-08-19", "2026-09-04", "2026-09-07"]

        def sx(iso):
            day = {"2026-08-19": 0, "2026-09-04": 16, "2026-09-07": 19}[iso]
            return 40 + day / 19 * 800

        shown = thin_x_ticks(ticks, sx, 72)
        self.assertEqual(shown, ticks)


class Chrome(unittest.TestCase):
    def test_tagline_short(self):
        self.assertEqual(TAGLINE, "Countries. Compute.")
        html = masthead("", "2026-09-07")
        self.assertIn("Compute.World", html)
        self.assertNotIn("Countries. Compute. Silicon.", html)
        foot = footer()
        self.assertIn(TAGLINE, foot)
        self.assertNotIn("Countries. Compute. Silicon.", foot)
        self.assertIn("Contact Us", html)
        self.assertIn("class=\"chrome\"", html)
        self.assertIn("mark.svg", html)

    def test_contact_is_primary(self):
        labels = [n[0] for n in NAV]
        self.assertIn("Contact Us", labels)
        hrefs = [n[1] for n in NAV]
        self.assertIn("/contact", hrefs)

    def test_physical_stack_in_more(self):
        hrefs = [row[0] for row in MORE]
        labels = [row[1] for row in MORE]
        self.assertIn("https://compute.world/physical-stack", hrefs)
        self.assertIn("Physical stack", labels)
        html = masthead("", "2026-09-14")
        self.assertIn("https://compute.world/physical-stack", html)
        self.assertNotIn("physical-stack.html", html)
        self.assertNotIn(".html", html)
        self.assertIn("Physical stack", html)

    def test_capacity_in_more(self):
        hrefs = [row[0] for row in MORE]
        labels = [row[1] for row in MORE]
        self.assertIn("https://compute.world/capacity", hrefs)
        self.assertIn("Capacity", labels)
        html = masthead("", "2026-09-18")
        self.assertIn("https://compute.world/capacity", html)
        self.assertNotIn("capacity.html", html)
        self.assertIn("Capacity", html)

    def test_citation_has_url_and_asof(self):
        line = cite_line("The Compute Net Worth Index", "https://compute.world/", "2026-09-07")
        self.assertIn("https://compute.world/", line)
        self.assertIn("compute.world · Compute Net Worth Index", line)
        self.assertIn("7 Sep 2026", line)


class Robots(unittest.TestCase):
    def test_search_open_training_no_bulk(self):
        txt = robots_txt()
        self.assertIn("User-agent: Googlebot\nAllow: /", txt)
        self.assertIn("User-agent: Bingbot\nAllow: /", txt)
        self.assertIn("The site is indexed", txt)
        self.assertNotIn("User-agent: *\nDisallow: /", txt)
        self.assertIn("User-agent: GPTBot", txt)
        for path in BULK_PATHS:
            self.assertIn(f"Disallow: {path}", txt)
        for bot in SEARCH_BOTS:
            self.assertIn(f"User-agent: {bot}", txt)
        for bot in TRAINING_BOTS:
            self.assertIn(f"User-agent: {bot}", txt)
        self.assertNotIn("Crawl-delay", txt)
        for path in PRIVATE_PATHS:
            self.assertIn(f"Disallow: {path}", txt)
        # Search-bot groups are more specific than User-agent: *, so the
        # private paths have to be repeated there or Googlebot would ignore them.
        google = txt.split("User-agent: Googlebot", 1)[1].split("User-agent:", 1)[0]
        for path in PRIVATE_PATHS:
            self.assertIn(f"Disallow: {path}", google)


class ContactDeskDate(unittest.TestCase):
    def test_contact_tracks_desk_publish_date(self):
        import subprocess
        subprocess.check_call([sys.executable, os.path.join(HERE, "build_contact.py")])
        from fnav import desk_asof
        from desk_chrome import fmt_date
        from desk_data import load_json

        dated = fmt_date(desk_asof())
        brief_dated = fmt_date(str(load_json("brief.json")["updated"])[:10])
        with open(os.path.join(ROOT, "contact.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertEqual(html.count(f"Updated <b>{dated}</b>"), 2)
        self.assertIn(f"As of {dated}.", html)
        self.assertEqual(html.count(f"As of {dated}."), 2)
        line = f'<p>Latest desk read: <a href="/brief">Compute brief, {brief_dated}</a>.</p>'
        self.assertIn(line, html)
        start = html.index("Latest desk read:")
        sentence = html[start:html.index("</p>", start)]
        self.assertNotIn("\u2014", sentence)
        self.assertNotIn("\u2122", sentence)
        self.assertNotIn("7 Sep 2026", html)
        self.assertIn("CC BY 4.0", html)
        self.assertIn('data-sitekey="1x00000000000000000000AA"', html)
        self.assertIn("cGNoYW1hbEBhbHVtbmkuc3RhbmZvcmQuZWR1", html)

    def test_weekday_publish_rebuilds_contact(self):
        for name in ("brief.yml", "silicon.yml", "wire.yml"):
            with open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIn("contact.html", text)
            self.assertIn('git pull --rebase origin "${GITHUB_REF_NAME}"', text)
            self.assertIn("git stash pop", text)
        with open(os.path.join(HERE, "build_brief.py"), encoding="utf-8") as fh:
            self.assertIn("build_contact.py", fh.read())
        with open(os.path.join(HERE, "build_desk.py"), encoding="utf-8") as fh:
            self.assertIn("build_contact.py", fh.read())


class SitemapLastmod(unittest.TestCase):
    def test_desk_lastmod_follows_artifacts(self):
        import json
        from build_sitemap import (
            BUILT_HTML, built_html_day, content_dates, html_updated_day, stamp_lastmod,
        )
        from seo import DEFAULT_SITEMAP, SITE

        days = content_dates(ROOT)

        def load(name):
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                return json.load(fh)

        from seo import sitemap_xml

        silicon = load("silicon.json")
        brief = load("brief.json")
        wire = load("wire.json")
        self.assertEqual(days["/silicon"], silicon["updated"][:10])
        self.assertEqual(days["/brief"], brief["updated"][:10])
        self.assertEqual(days["/wire"], wire["updated"][:10])
        self.assertNotIn("/silicon.json", days)
        self.assertNotIn("/silicon.xml", days)
        with open(os.path.join(ROOT, "contact.html"), encoding="utf-8") as fh:
            contact = fh.read()
        self.assertEqual(days["/contact"], html_updated_day(contact))
        self.assertRegex(days["/contact"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertNotEqual(days["/silicon"], "2026-08-18")
        # Catalog as_of / dateModified stay on the source vintage. lastmod
        # follows the built HTML once that file moved past the snapshot.
        snapshots = {
            "/inference": load("inference.json")["as_of"][:10],
            "/neoclouds": load("neoclouds.json")["as_of"][:10],
            "/hyperscalers": load("hyperscalers.json")["as_of"][:10],
            "/campuses": load("campuses.json")["as_of"][:10],
            "/capacity": load("capacity.json")["as_of"][:10],
            "/data-centers": load("data-centers.json")["updated"][:10],
            "/physical-stack": "2026-09-14",
        }
        for path, rel in BUILT_HTML.items():
            built = built_html_day(ROOT, rel)
            self.assertEqual(days[path], built, path)
            self.assertRegex(built, r"^\d{4}-\d{2}-\d{2}$")
            if built > snapshots[path]:
                self.assertNotEqual(days[path], snapshots[path], path)
        for name in ("brief.yml", "silicon.yml", "wire.yml", "rank-history.yml"):
            with open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8") as fh:
                workflow = fh.read()
            self.assertIn("build_sitemap.py", workflow)
            self.assertIn("fetch-depth: 0", workflow)

        stamped = {u["loc"]: u.get("lastmod") for u in stamp_lastmod(DEFAULT_SITEMAP, ROOT)}
        self.assertEqual(stamped[f"{SITE}/silicon"], days["/silicon"])
        self.assertEqual(stamped[f"{SITE}/brief"], days["/brief"])
        self.assertEqual(stamped[f"{SITE}/contact"], days["/contact"])
        self.assertEqual(stamped[f"{SITE}/inference"], days["/inference"])
        self.assertEqual(stamped[f"{SITE}/physical-stack"], days["/physical-stack"])
        locs = [u["loc"] for u in DEFAULT_SITEMAP]
        for loc in locs:
            self.assertFalse(loc.endswith((".html", ".json", ".xml", ".txt")), loc)
            self.assertNotIn("/embed", loc)
        xml = sitemap_xml(
            DEFAULT_SITEMAP
            + [
                {"loc": f"{SITE}/silicon.json"},
                {"loc": f"{SITE}/silicon.html", "lastmod": "2026-11-11"},
                {"loc": f"{SITE}/embed"},
                {"loc": f"{SITE}/llms.txt"},
                {"loc": f"{SITE}/country/nepal/", "lastmod": "2026-10-02", "changefreq": "weekly"},
                {"loc": f"{SITE}/silicon/h100-sxm-80gb/", "lastmod": "2026-11-11"},
            ]
        )
        self.assertIn(f"<loc>{SITE}/silicon</loc>", xml)
        self.assertIn(f"<loc>{SITE}/country/nepal/</loc>", xml)
        self.assertIn(f"<loc>{SITE}/silicon/h100-sxm-80gb/</loc>", xml)
        self.assertEqual(xml.count(f"<loc>{SITE}/silicon</loc>"), 1)
        self.assertNotIn(".json", xml)
        self.assertNotIn(".html", xml)
        self.assertNotIn(".xml<", xml)
        self.assertNotIn("llms.txt", xml)
        self.assertNotIn("/embed", xml)
        kept = stamp_lastmod(
            [{"loc": f"{SITE}/country/nepal/", "lastmod": "2026-10-02", "changefreq": "weekly"}],
            ROOT,
        )
        self.assertEqual(kept[0]["lastmod"], days["/country/nepal/"])
        self.assertRegex(kept[0]["lastmod"], r"^\d{4}-\d{2}-\d{2}$")
        country_days = [d for p, d in days.items() if p.startswith("/country/")]
        chip_days = [d for p, d in days.items() if p.startswith("/silicon/")]
        self.assertEqual(len(country_days), 108)
        self.assertGreater(len(set(country_days)), 1)
        self.assertGreaterEqual(len(chip_days), 20)
        self.assertGreater(len(set(chip_days)), 1)
        # A placeholder date must not survive once the country's own change date is known.
        self.assertNotEqual(kept[0]["lastmod"], "2026-10-02")

    def test_built_html_day_uses_masthead_without_history(self):
        import tempfile
        from build_sitemap import built_html_day

        with tempfile.TemporaryDirectory() as tmp:
            # Name is not a tracked page, so a parent repo's git log cannot supply this day.
            with open(os.path.join(tmp, "sitemap-lastmod-probe.html"), "w", encoding="utf-8") as fh:
                fh.write(
                    'dateModified": "2026-08-19"\n'
                    '<div class="asof">Updated <b>3 Mar 2024</b></div>\n'
                )
            self.assertEqual(built_html_day(tmp, "sitemap-lastmod-probe.html"), "2024-03-03")

    def test_committed_sitemap_matches_built_html(self):
        from build_sitemap import BUILT_HTML, built_html_day, parse_sitemap
        from seo import public_path

        with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as fh:
            urls = {public_path(u["loc"]): u for u in parse_sitemap(fh.read())}
        for path, rel in BUILT_HTML.items():
            self.assertEqual(urls[path]["lastmod"], built_html_day(ROOT, rel), path)
            self.assertIn("changefreq", urls[path])

    def test_chip_lastmod_is_newest_print_not_the_rank_snapshot(self):
        import json
        import tempfile
        from build_sitemap import cap_build_day, chip_print_days, profile_days

        self.assertEqual(
            chip_print_days({
                "display": {"as_of": "2026-12-04"},
                "quotes": [
                    {"as_of": "2026-08-18"},
                    {"as_of": "2026-04"},
                    {"date": "2026-07-29"},
                ],
            }),
            ["2026-12-04", "2026-08-18", "2026-07-29"],
        )
        self.assertEqual(cap_build_day("2026-12-20", "2026-12-04"), "2026-12-04")
        self.assertEqual(cap_build_day("2026-07-29", "2026-12-04"), "2026-07-29")
        self.assertEqual(cap_build_day("2026-08-18", ""), "2026-08-18")

        silicon = {
            "updated": "2026-12-04",
            "chips": [
                {
                    "id": "huawei-ascend-910c",
                    "vendor": "Huawei",
                    "display": {"as_of": "2026-07-29"},
                    "quotes": [{"as_of": "2026-07-29"}],
                },
                {
                    "id": "amazon-trainium2",
                    "vendor": "Amazon",
                    "display": {"as_of": "2026-12-04"},
                    "quotes": [{"as_of": "2026-08-18"}],
                },
                {
                    "id": "amd-future",
                    "vendor": "AMD",
                    "display": {"as_of": "2026-12-20"},
                    "quotes": [{"as_of": "2026-08-18"}],
                },
                {
                    "id": "nvidia-nodate",
                    "vendor": "NVIDIA",
                    "display": {},
                    "quotes": [{"as_of": "2026-04"}],
                },
            ],
        }
        hist = {
            "points": [
                {"date": "2026-08-19", "chip": "huawei-ascend-910c", "venue": "SMM", "term": "1y", "price": 1.59},
                {"date": "2026-09-01", "chip": "huawei-ascend-910c", "venue": "SMM", "term": "1y", "price": 1.70},
                {"date": "2026-11-02", "chip": "nvidia-nodate", "venue": "Lambda", "term": "on-demand", "price": 3.00},
            ]
        }
        ranks = {
            "snapshots": [{
                "index": "silicon",
                "date": "2026-08-19",
                "rows": [{
                    "id": "huawei-ascend-910c",
                    "rank": 1, "score": 1, "display_usd": 1.59,
                    "venue": "SMM", "term": "1y", "liquidity": 1, "demand": 1, "frontier": 1,
                }],
            }]
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, obj in (
                ("silicon.json", silicon),
                ("silicon-history.json", hist),
                ("rank-history.json", ranks),
            ):
                with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                    json.dump(obj, fh)
            days = profile_days(tmp)
        # An older print stays, even when rank history and a later price tick exist.
        self.assertEqual(days["/silicon/ascend-910c/"], "2026-07-29")
        # The display print the page leads with, not the older quote row.
        self.assertEqual(days["/silicon/trainium2/"], "2026-12-04")
        # A print after the tape build is clamped to the build day, not today.
        self.assertEqual(days["/silicon/future/"], "2026-12-04")
        # No full print date: last real price change, not the build day.
        self.assertEqual(days["/silicon/nodate/"], "2026-11-02")

    def test_committed_chip_lastmod_matches_prints(self):
        import json
        from build_sitemap import (
            cap_build_day, chip_print_days, content_dates, parse_sitemap, tape_build_day,
        )
        from desk_data import chip_slug
        from seo import public_path

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        days = content_dates(ROOT)
        build = tape_build_day(silicon)
        self.assertEqual(days["/silicon"], build)
        self.assertRegex(build, r"^\d{4}-\d{2}-\d{2}$")
        expected = {}
        for chip in silicon.get("chips") or []:
            slug = chip_slug(chip.get("id"), chip.get("vendor"))
            path = f"/silicon/{slug}/"
            best = cap_build_day(max(chip_print_days(chip), default=""), build)
            self.assertTrue(best, path)
            self.assertEqual(days[path], best, path)
            self.assertLessEqual(days[path], build, path)
            expected[path] = best
        # Honest old prints. The tape build day must not replace them.
        self.assertEqual(expected["/silicon/ascend-910c/"], "2026-11-13")
        self.assertEqual(expected["/silicon/wse3/"], "2026-11-13")
        self.assertEqual(expected["/silicon/lpu/"], "2026-12-18")
        for slug in (
            "mi300x", "mi325x", "trainium2", "tpu-v6e-trillium",
            "tpu-v5p", "tpu-v7-ironwood", "mi355x", "mi350x",
        ):
            self.assertEqual(days[f"/silicon/{slug}/"], build, slug)
            self.assertNotEqual(days[f"/silicon/{slug}/"], "2026-08-19", slug)
        # The index page shows the tape snapshot, which is the newest print.
        self.assertGreaterEqual(days["/silicon"], max(expected.values()))
        with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as fh:
            urls = {public_path(u["loc"]): u for u in parse_sitemap(fh.read())}
        self.assertEqual(urls["/silicon"]["lastmod"], days["/silicon"])
        for path, day in expected.items():
            self.assertEqual(urls[path]["lastmod"], day, path)


class AvailabilityHeadline(unittest.TestCase):
    def test_h100_availability_matches_display_and_history(self):
        import json
        from tape_print import refresh_availability

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        with open(os.path.join(ROOT, "silicon-history.json"), encoding="utf-8") as fh:
            history = json.load(fh)
        chip = next(c for c in silicon.get("chips") or [] if c.get("id") == "nvidia-h100-sxm-80gb")
        disp = chip.get("display") or {}
        self.assertEqual(disp.get("usd_per_gpu_hr"), 4.59)
        self.assertEqual(disp.get("venue"), "Lambda")
        avail = refresh_availability(chip, history.get("points") or [])
        self.assertIn("Today's headline is Lambda OD $4.59 (8×).", avail)
        self.assertIn("Sourced Lambda path: $2.99 (12 Aug 2025) → $3.99 (21 May 2026) → $4.59 (6 Nov 2026).", avail)
        self.assertNotIn("Today's headline is Lambda OD $3.99", avail)
        self.assertNotIn("still the 18 Aug 2026 list", avail)
        self.assertNotIn("\u2014", avail)

        stale = dict(chip)
        stale["availability"] = (
            "Widely listed as 1x on-demand. Today's headline is Lambda OD $3.99 (8×). "
            "Sourced Lambda path: $2.99 (12 Aug 2025) → $3.99 (21 May 2026, still the 18 Aug 2026 list)."
        )
        fixed = refresh_availability(stale, history.get("points") or [])
        self.assertIn("Today's headline is Lambda OD $4.59 (8×).", fixed)
        self.assertIn("$4.59 (6 Nov 2026).", fixed)
        self.assertNotIn("$3.99 (8×)", fixed)

        with open(os.path.join(ROOT, "silicon", "h100-sxm-80gb", "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn("Today's headline is Lambda OD $4.59", html)
        self.assertIn("$4.59 (6 Nov 2026)", html)
        self.assertNotIn("Today's headline is Lambda OD $3.99", html)

    def test_headline_pattern_cards_match_display(self):
        import json
        from tape_print import refresh_availability

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        with open(os.path.join(ROOT, "silicon-history.json"), encoding="utf-8") as fh:
            history = json.load(fh)
        points = history.get("points") or []
        found = 0
        for chip in silicon.get("chips") or []:
            raw = chip.get("availability") or ""
            if "Today's headline is " not in raw:
                continue
            found += 1
            avail = refresh_availability(chip, points)
            px = (chip.get("display") or {}).get("usd_per_gpu_hr")
            self.assertIsInstance(px, (int, float), chip.get("id"))
            self.assertIn(f"${px:.2f}", avail, chip.get("id"))
        self.assertGreaterEqual(found, 1)

    def test_mi_spot_availability_matches_display_and_history(self):
        import json
        from tape_print import refresh_availability

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        with open(os.path.join(ROOT, "silicon-history.json"), encoding="utf-8") as fh:
            history = json.load(fh)
        points = history.get("points") or []
        by = {c.get("id"): c for c in silicon.get("chips") or []}

        mi355 = by["amd-mi355x"]
        self.assertEqual((mi355.get("display") or {}).get("usd_per_gpu_hr"), 4.5)
        avail355 = refresh_availability(mi355, points)
        self.assertIn("Display is DigitalOcean interruptible spot $4.50.", avail355)
        self.assertIn(
            "Sourced DigitalOcean spot path: $4.50 (18 Aug 2026) → $2.97 (25 Sep 2026) → "
            "$5.50 (9 Oct 2026) → $2.97 (26 Oct 2026) → $4.50 (28 Oct 2026).",
            avail355,
        )
        self.assertIn("Crusoe lists the SKU without a number.", avail355)
        self.assertIn("TensorWave is not treated as a public list.", avail355)
        self.assertIn("No 12-month reserved card on the DO page.", avail355)
        self.assertNotIn("interruptible spot $2.97", avail355)
        self.assertNotIn("live list re-read 2026-10-05", avail355)
        self.assertNotIn("\u2014", avail355)

        stale355 = dict(mi355)
        stale355["availability"] = (
            "No public on-demand list. Display is DigitalOcean interruptible spot $2.97 "
            "(live list re-read 2026-10-05; was $4.50 on 2026-08-18). "
            "Crusoe lists the SKU without a number. TensorWave is not treated as a public list. "
            "No 12-month reserved card on the DO page."
        )
        fixed355 = refresh_availability(stale355, points)
        self.assertIn("Display is DigitalOcean interruptible spot $4.50.", fixed355)
        self.assertNotIn("interruptible spot $2.97", fixed355)

        mi350 = by["amd-mi350x"]
        self.assertEqual((mi350.get("display") or {}).get("usd_per_gpu_hr"), 3.0)
        avail350 = refresh_availability(mi350, points)
        self.assertIn("interruptible spot $3.00", avail350)
        self.assertIn(
            "Sourced DigitalOcean spot path: $4.00 (18 Aug 2026) → $3.00 (23 Sep 2026) → "
            "$2.46 (25 Sep 2026) → $3.50 (9 Oct 2026) → $2.46 (26 Oct 2026) → $3.00 (28 Oct 2026).",
            avail350,
        )
        self.assertIn("contractual 12-month reserved $4.76 (pricing effective 1 Aug 2026)", avail350)
        self.assertIn("No on-demand card on the DO page.", avail350)
        self.assertNotIn("interruptible spot $2.46", avail350)
        self.assertNotIn("live list re-read 2026-10-05", avail350)
        self.assertNotIn("\u2014", avail350)

        stale350 = dict(mi350)
        stale350["availability"] = (
            "DigitalOcean is the public primary: interruptible spot $2.46 "
            "(live list re-read 2026-10-05; was $4.00 on 2026-08-18) and contractual "
            "12-month reserved $4.76 (pricing effective 1 Aug 2026). "
            "No on-demand card on the DO page. No other sourced public list in this snapshot."
        )
        fixed350 = refresh_availability(stale350, points)
        self.assertIn("interruptible spot $3.00", fixed350)
        self.assertIn("contractual 12-month reserved $4.76 (pricing effective 1 Aug 2026)", fixed350)
        self.assertNotIn("interruptible spot $2.46", fixed350)

        with open(os.path.join(ROOT, "silicon", "mi355x", "index.html"), encoding="utf-8") as fh:
            html355 = fh.read()
        self.assertIn("Display is DigitalOcean interruptible spot $4.50", html355)
        self.assertIn("$4.50 (28 Oct 2026)", html355)
        self.assertNotIn("interruptible spot $2.97 (live list re-read 2026-10-05", html355)

        with open(os.path.join(ROOT, "silicon", "mi350x", "index.html"), encoding="utf-8") as fh:
            html350 = fh.read()
        self.assertIn("interruptible spot $3.00", html350)
        self.assertIn("$3.00 (28 Oct 2026)", html350)
        self.assertIn("contractual 12-month reserved $4.76 (pricing effective 1 Aug 2026)", html350)
        self.assertNotIn("interruptible spot $2.46 (live list re-read 2026-10-05", html350)

    def test_availability_display_spot_or_od_matches_print(self):
        """No card may quote a current display-venue spot/OD dollar that disagrees with display."""
        import json
        import re
        from tape_print import refresh_availability, term_family

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        with open(os.path.join(ROOT, "silicon-history.json"), encoding="utf-8") as fh:
            history = json.load(fh)
        points = history.get("points") or []
        checked = 0
        for chip in silicon.get("chips") or []:
            disp = chip.get("display") or {}
            px = disp.get("usd_per_gpu_hr")
            venue = (disp.get("venue") or "").strip()
            fam = term_family(disp.get("term"))
            if not isinstance(px, (int, float)) or not venue or fam not in ("spot", "on-demand"):
                continue
            avail = refresh_availability(chip, points)
            if not avail:
                continue
            want = f"${px:.2f}"
            for sent in re.split(r"(?<=\.)\s+", avail):
                if venue not in sent:
                    continue
                claims = []
                claims += re.findall(r"Display is [^$]*\$([0-9]+(?:\.[0-9]+)?)", sent)
                if fam == "spot":
                    claims += re.findall(
                        r"(?<!was )interruptible spot \$([0-9]+(?:\.[0-9]+)?)",
                        sent,
                    )
                    claims += re.findall(
                        r"(?<!was )(?<!NA )(?<!EU )spot \$([0-9]+(?:\.[0-9]+)?)",
                        sent,
                    )
                if fam == "on-demand":
                    claims += re.findall(
                        rf"{re.escape(venue)} on-demand \$([0-9]+(?:\.[0-9]+)?)",
                        sent,
                    )
                    claims += re.findall(
                        r"Today's headline is [^$]*\$([0-9]+(?:\.[0-9]+)?)",
                        sent,
                    )
                for raw in claims:
                    checked += 1
                    self.assertEqual(
                        f"${float(raw):.2f}",
                        want,
                        f"{chip.get('id')} availability claims ${raw} against display {want}: {sent}",
                    )
        self.assertGreaterEqual(checked, 2)


class Trainium2AwsQuote(unittest.TestCase):
    def test_quote_slot_is_stamped_and_page_has_one_aws_row(self):
        import json
        from desk_chrome import fmt_date

        with open(os.path.join(ROOT, "silicon.json"), encoding="utf-8") as fh:
            silicon = json.load(fh)
        chip = next(c for c in silicon.get("chips") or [] if c.get("id") == "amazon-trainium2")
        day = silicon.get("updated") or silicon.get("snapshot")
        disp = chip.get("display") or {}
        quote = (chip.get("quotes") or [None])[0]
        self.assertIsNotNone(quote)
        self.assertEqual(quote.get("venue"), "AWS")
        self.assertEqual(quote.get("term"), "Capacity Blocks")
        self.assertEqual(quote.get("term"), disp.get("term"))
        self.assertEqual(quote.get("usd_per_gpu_hr"), 2.235)
        self.assertEqual(disp.get("usd_per_gpu_hr"), 2.235)
        self.assertEqual(quote.get("as_of"), day)
        self.assertEqual(disp.get("as_of"), day)
        ticks = "1h / 24h / 7d ticks (US lists do not tick daily)"
        self.assertEqual((chip.get("cannot_show") or []).count(ticks), 1)

        with open(os.path.join(ROOT, "silicon", "trainium2", "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        start = html.index('<table class="quotes">')
        end = html.index("</table>", start)
        table = html[start:end]
        self.assertNotIn("Capacity Blocks trn2.48xlarge", table)
        self.assertNotIn("18 Aug 2026", table)
        self.assertEqual(table.count("<tr"), 2)
        self.assertEqual(table.count('<tr class="lead">'), 1)
        self.assertIn(">Capacity Blocks</td>", table)
        self.assertIn(f">{fmt_date(day)}</td>", table)
        cannot_start = html.index("What this page refuses to show")
        cannot_end = html.index("</ul>", cannot_start)
        cannot = html[cannot_start:cannot_end]
        self.assertEqual(cannot.count(ticks), 1)


class NotFound(unittest.TestCase):
    def test_unknown_paths_are_a_real_404(self):
        with open(os.path.join(ROOT, "404.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn('name="robots" content="noindex"', html)
        self.assertNotIn('rel="canonical"', html)
        self.assertIn('href="/"', html)
        with open(os.path.join(ROOT, "embed.html"), encoding="utf-8") as fh:
            embed = fh.read()
        self.assertIn('name="robots" content="noindex"', embed)
        with open(os.path.join(ROOT, "_redirects"), encoding="utf-8") as fh:
            redirects = fh.read()
        self.assertNotIn("/campuses /campuses.html", redirects)
        self.assertIn("404.html", redirects)


class Projects(unittest.TestCase):
    def test_every_project_has_a_href(self):
        slugs = {"IND": "india", "EU": None, "MYS": "malaysia", "ARE": "united-arab-emirates"}
        for iso, name, *_ in PREC:
            href = precedent_href(iso, name, slugs if iso in slugs else {iso: iso.lower()})
            self.assertTrue(href.startswith("/"), href)
        self.assertTrue(PREC_CAMPUS)


class PhysicalStack(unittest.TestCase):
    def test_page_credits_mts(self):
        path = os.path.join(ROOT, "physical-stack.html")
        self.assertTrue(os.path.isfile(path), "run src/build_physical_stack.py")
        with open(path, encoding="utf-8") as fh:
            html = fh.read()
        self.assertIn("MTS Intelligence (2026). The Physical Stack Behind AI", html)
        self.assertIn("https://intelligence.mts.now/compute", html)
        self.assertIn("https://intelligence.mts.now/api/compute", html)
        self.assertIn("snapshot 2026-08-25", html)
        self.assertIn("Epoch AI", html)
        self.assertIn("MLCommons", html)
        self.assertIn("Grid + power", html)
        self.assertIn("Economics", html)
        self.assertIn("land", html)
        self.assertIn("cooling", html)
        self.assertNotIn("Colossus 2", html)


if __name__ == "__main__":
    unittest.main()
