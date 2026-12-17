"""Render country landing pages (/suppliers/<slug>.html) and the /suppliers/ hub
from the `suppliers` array in index.html, so they never drift from the directory.

Usage:  python build/render_countries.py
"""
from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "suppliers"
BASE = "https://thepeptideradar.com"
YEAR = date.today().year
SHELL = (ROOT / "peptides" / "bpc-157.html").read_text(encoding="utf-8")

EU = {"Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic", "Denmark",
      "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy",
      "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal",
      "Romania", "Slovakia", "Slovenia", "Spain", "Sweden"}

COUNTRIES = [
    {"slug": "united-states", "name": "the United States", "short": "USA", "flag": "🇺🇸",
     "match": {"United States"},
     "lead": "Research peptide suppliers that ship within the United States, with links to their published COAs, the labs that test them, and their shipping times.",
     "local": "US researchers have the widest choice of any country in the directory. Most domestic suppliers ship in 1 to 5 business days, and many publish lot-specific certificates from independent labs such as Janoshik, Chromate, ILS Laboratories or Freedom Diagnostics. Compare the testing source on each card: a supplier-issued certificate is not the same as an independent third-party report."},
    {"slug": "canada", "name": "Canada", "short": "Canada", "flag": "🇨🇦",
     "match": {"Canada"},
     "lead": "Research peptide suppliers that ship to Canada, including Canadian-based stores with domestic shipping, with links to their published COAs and testing labs.",
     "local": "Ordering from a supplier based in Canada usually means faster domestic delivery (Canada Post or courier) and no cross-border customs delays. Several Canadian suppliers in the directory publish batch-specific Janoshik reports; others publish partial testing. Each card states what is actually published."},
    {"slug": "united-kingdom", "name": "the United Kingdom", "short": "UK", "flag": "🇬🇧",
     "match": {"United Kingdom"},
     "lead": "Research peptide suppliers that ship to the UK, including UK-based stores with next-day Royal Mail delivery, with links to their published COAs.",
     "local": "UK-based suppliers avoid post-Brexit import delays and typically deliver in 1 to 2 days. Check whether a supplier's certificates come from an independent lab and match a specific batch before ordering."},
    {"slug": "australia", "name": "Australia", "short": "Australia", "flag": "🇦🇺",
     "match": {"Australia"},
     "lead": "Research peptide suppliers that ship to Australia, including stores holding stock in Australia, with links to their published COAs and shipping details.",
     "local": "Suppliers holding stock inside Australia avoid international shipping and border inspection delays. The list below separates locally based stores from international ones that ship to Australia."},
    {"slug": "netherlands", "name": "the Netherlands", "short": "Netherlands", "flag": "🇳🇱",
     "match": {"Netherlands"},
     "lead": "Research peptide suppliers that ship to the Netherlands, including Dutch stores shipping via PostNL, with links to their published Janoshik and third-party COAs.",
     "local": "Dutch suppliers usually ship next business day via PostNL or DHL, and several also cover Belgium, Germany and France. Many EU-based stores in the directory ship to the Netherlands too."},
    {"slug": "europe", "name": "Europe", "short": "Europe", "flag": "🇪🇺",
     "match": EU,
     "lead": "Research peptide suppliers that ship within the European Union, with links to their published COAs, testing labs and the EU countries they cover.",
     "local": "Ordering from an EU-based supplier avoids customs checks between member states. Coverage varies: some stores ship EU-wide, others only to neighbouring countries. Each card lists where the supplier ships."},
]


GUIDES = [("bpc-157", "BPC-157"), ("tb-500", "TB-500"), ("retatrutide", "Retatrutide"),
          ("tirzepatide", "Tirzepatide"), ("semaglutide", "Semaglutide"), ("ghk-cu", "GHK-Cu"),
          ("ipamorelin", "Ipamorelin"), ("mots-c", "MOTS-c"), ("nad", "NAD+")]


def parse_suppliers() -> list[dict]:
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    start = src.index("const suppliers = [")
    body = src[start:src.index("\n];", start)]
    out = []
    for line in re.findall(r"^\s*\{name:.*\},?\s*$", body, re.M):
        def s(key):
            m = re.search(key + r':"((?:[^"\\]|\\.)*)"', line)
            return m.group(1).replace('\\"', '"') if m else ""

        def arr(key):
            m = re.search(key + r":\[([^\]]*)\]", line)
            return re.findall(r'"([^"]*)"', m.group(1)) if m else []

        out.append({
            "name": s("name"), "country": s("country"), "flag": s("flag"), "url": s("url"),
            "note": s("note"), "shipping": s("shipping"), "tags": arr("tags"),
            "shipsTo": arr("shipsTo"), "peptides": arr("catalog") or arr("peptides"),
            "featured": "featured:true" in line,
            "promo": s("promo"), "pitch": s("pitch"), "chips": arr("peptides"),
            "spotlight": "spotlight:true" in line, "guides": arr("guides"),
        })
    return out


def shell_part(start: str, end: str) -> str:
    i = SHELL.index(start)
    return SHELL[i:SHELL.index(end, i) + len(end)]


HEAD_ASSETS = shell_part('<script async src="https://www.googletagmanager.com', "</head>")
NAV = shell_part("<nav>", "</nav>")
FOOTER = SHELL[SHELL.index("<footer>"):]
EXTRA_CSS = ("<style>.promo{border-style:dashed!important;border-color:rgba(255,193,7,.4)!important;text-decoration:none;color:inherit;display:flex;flex-direction:column}.promo-tag{color:#ffc107;font-size:11px;font-weight:800;letter-spacing:.8px;text-transform:uppercase;margin-bottom:8px}.promo-cta{background:transparent!important;color:#ffc107!important;border:1px solid rgba(255,193,7,.45)}"
             ".feat{border-color:rgba(78,207,122,.5)}.badge{display:inline-block;font-size:10px;"
             "font-weight:700;letter-spacing:1px;text-transform:uppercase;color:#0a0a0f;background:var(--green);"
             "border-radius:5px;padding:2px 7px;margin-bottom:8px}.card-note{font-size:13px;color:var(--text2);"
             "margin-bottom:12px}.countries{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:48px}"
             ".countries a{background:var(--bg2);border:0.5px solid var(--border);border-radius:8px;padding:8px 14px;"
             "font-size:14px;color:var(--text)}h3.sub{font-family:'Outfit',sans-serif;font-size:20px;margin:0 0 14px}"
             "</style>")

e = html.escape


def featured_card(s: dict, meta: str | None = None) -> str:
    """Rich gold card for paid Featured suppliers (country pages + guides)."""
    href = s["url"] + ("&" if "?" in s["url"] else "?") + "utm_source=thepeptideradar&utm_medium=referral&utm_campaign=featured"
    meta = meta or (s["country"] + (f" · {s['shipping']}" if s["shipping"] and not s["shipping"].lower().startswith("see ") else ""))
    chips = "".join(f'<span class="tag" style="border-color:rgba(255,193,7,.35);color:#ffd54f">{e(p)}</span>' for p in (s["chips"] or s["peptides"])[:8])
    promo = (f'      <div style="background:rgba(255,193,7,.1);border:.5px solid rgba(255,193,7,.45);color:#ffd54f;font-size:13px;font-weight:600;padding:8px 12px;border-radius:10px;margin:10px 0">{e(s["promo"])}</div>\n' if s["promo"] else "")
    return (f'    <div class="card feat" style="border:1px solid rgba(255,193,7,.55);background:linear-gradient(145deg,rgba(255,193,7,.09),rgba(255,193,7,.02) 60%,transparent);box-shadow:0 0 40px rgba(255,193,7,.08)">\n'
            f'      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><span style="background:linear-gradient(90deg,rgba(255,193,7,.2),rgba(255,193,7,.06));border:.5px solid rgba(255,193,7,.5);color:#ffc107;font-size:10px;font-weight:800;letter-spacing:.8px;padding:4px 10px;border-radius:100px;text-transform:uppercase">★ Featured</span><span style="color:#ffc107;font-size:10px;font-weight:700;letter-spacing:.6px;text-transform:uppercase">COAs published</span></div>\n'
            f'      <div class="card-name" style="font-size:1.15em">{s["flag"]} {e(s["name"])}</div>\n'
            f'      <div class="card-meta">{e(meta)}</div>\n'
            f'      <div class="card-note" style="color:inherit;opacity:.9">{e(s["pitch"] or s["note"])}</div>\n{promo}'
            f'      <div class="card-tags">{chips}</div>\n'
            f'      <a class="card-cta" href="{e(href)}" target="_blank" rel="noopener sponsored" style="background:linear-gradient(90deg,#ffc107,#ffb300);color:#111;border-color:#ffc107;font-weight:800">Visit {e(s["name"])} →</a>\n'
            f'    </div>')


def card(s: dict, here: str) -> str:
    meta = s["country"] if s["country"] == here else f"Ships from {s['country']}"
    if s["shipping"] and not s["shipping"].lower().startswith("see "):
        meta += f" · {s['shipping']}"
    if s["featured"]:
        return featured_card(s, meta)
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in s["tags"][:4])
    note = f'<div class="card-note">{e(s["note"])}</div>' if s["note"] else ""
    badge = '<span class="badge">Featured · paid placement</span>' if s["featured"] else ""
    if s["featured"]:
        href = s["url"] + ("&" if "?" in s["url"] else "?") + "utm_source=thepeptideradar&utm_medium=referral&utm_campaign=featured"
        rel = "noopener sponsored"
    else:
        href, rel = s["url"], "noopener noreferrer nofollow"
    return (f'    <div class="card{" feat" if s["featured"] else ""}">{badge}\n'
            f'      <div class="card-name">{s["flag"]} {e(s["name"])}</div>\n'
            f'      <div class="card-meta">{e(meta)}</div>\n{note}\n'
            f'      <div class="card-tags">{tags}</div>\n'
            f'      <a class="card-cta" href="{e(href)}" target="_blank" rel="{rel}">Visit {e(s["name"])} →</a>\n'
            f'    </div>')


def ships_to(s: dict, c: dict) -> bool:
    return bool(c["match"] & (set(s["shipsTo"]) | {s["country"]}))


def page(c: dict, sups: list[dict], all_countries: list[dict]) -> str:
    here = next(iter(c["match"])) if len(c["match"]) == 1 else None
    rel = [s for s in sups if ships_to(s, c)]
    local = [s for s in rel if s["country"] in c["match"]]
    intl = [s for s in rel if s["country"] not in c["match"]]
    key = lambda s: (not s["featured"], s["name"].lower())
    local.sort(key=key); intl.sort(key=key)
    n, nl = len(rel), len(local)
    url = f"{BASE}/suppliers/{c['slug']}.html"
    title = f"Research Peptide Suppliers in {c['short']} ({YEAR}): COAs Compared | ThePeptideRadar"
    desc = (f"{n} research peptide suppliers that ship to {c['name']}, {nl} based there. "
            f"Compare published COAs, testing labs and shipping times. Paid placements are labelled.")
    based = c["short"] if c["slug"] != "europe" else "the EU"
    faqs = [
        (f"Which peptide suppliers ship to {c['name']}?",
         f"ThePeptideRadar currently lists {n} research peptide suppliers that ship to {c['name']}, {nl} of them based in {based}. Each is listed above with its testing source and shipping details."),
        ("Do these suppliers publish COAs?",
         "Most do. Each card links to the supplier's site and states what is published: independent third-party reports (for example Janoshik or Chromate), supplier-issued certificates, or partial testing. Always check that a certificate matches the batch you order."),
        ("Do suppliers pay to be listed?",
         "No. Standard listings are free. Some suppliers pay for a Featured placement, which is labelled on the card and never changes their testing data or COA information."),
        ("Are these products for human use?",
         "No. Suppliers in the directory sell research peptides labelled for laboratory research use only. Check the regulations that apply where you live before ordering."),
    ]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    list_ld = {"@context": "https://schema.org", "@type": "ItemList",
               "name": f"Research peptide suppliers shipping to {c['name']}",
               "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {
                   "@type": "Organization", "name": s["name"], "url": s["url"],
                   "address": {"@type": "PostalAddress", "addressCountry": s["country"]}}}
                   for i, s in enumerate(local + intl)]}
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Suppliers by country", "item": BASE + "/suppliers/"},
        {"@type": "ListItem", "position": 3, "name": c["short"], "item": url}]}
    popular = {}
    for s in rel:
        for p in s["peptides"]:
            popular[p] = popular.get(p, 0) + 1
    guides = {g.stem: g for g in (ROOT / "peptides").glob("*.html") if g.stem != "index"}
    guide_links = []
    for slug, label in GUIDES:
        if slug in guides:
            guide_links.append(f'<a href="/peptides/{slug}.html">{e(label)}</a>')
    others = "".join(f'<a href="/suppliers/{o["slug"]}.html">{o["flag"]} {e(o["short"])}</a>'
                     for o in all_countries if o["slug"] != c["slug"])
    nfeat = sum(1 for s in rel if s["featured"])
    left = max(0, 3 - nfeat)
    promo = (f'    <a class="card promo" href="/advertise.html"><span class="promo-tag">★ {left} of 3 Featured spots open</span>\n'
             f'      <div class="card-name">Your brand first on this page</div>\n'
             f'      <div class="card-note">Featured suppliers appear at the top of the {e(c["short"])} page, the homepage and the directory. $99/month, cancel any time.</div>\n'
             f'      <span class="card-cta promo-cta">Get featured →</span>\n    </a>') if left else ""
    sections = ""
    if local:
        sections += (f'  <h2 class="section">Suppliers based in {e(based)} ({nl})</h2>\n  <div class="grid">\n'
                     + "\n".join([card(s, s["country"]) for s in local] + ([promo] if promo else [])) + "\n  </div>\n")
    if intl:
        sections += (f'  <h2 class="section">International suppliers shipping to {e(c["name"])} ({len(intl)})</h2>\n  <div class="grid">\n'
                     + "\n".join(card(s, "") for s in intl) + "\n  </div>\n")
    faq_html = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    return f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:title" content="{e(f'Research Peptide Suppliers in {c["short"]}: COAs Compared')}"/>
<meta property="og:description" content="{e(desc)}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta property="og:type" content="website"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:image" content="{BASE}/og-image.png"/>
<meta name="google" content="notranslate"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(list_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumb_ld, ensure_ascii=False)}</script>
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / <a href="/suppliers/">Suppliers by country</a> / {e(c["short"])}</div>
  <h1>Research Peptide Suppliers in <em>{e(c["short"])}</em></h1>
  <p class="lead">{e(c["lead"])}</p>
  <div class="intro">
    <h2>{c["flag"]} At a glance</h2>
    <p>{n} suppliers in the directory ship to {e(c["name"])}; {nl} are based there. {e(c["local"])}</p>
    <p>ThePeptideRadar is an independent directory, not a vendor. We link to what each supplier publishes so you can review it yourself. Standard listings are free, and paid Featured placements are labelled.</p>
  </div>
{sections}
  <h3 class="sub">Peptide guides</h3>
  <div class="countries">{"".join(guide_links)}</div>
  <h3 class="sub">Other countries</h3>
  <div class="countries">{others}</div>
  <h2 class="section">Frequently Asked Questions</h2>
{faq_html}
  <div class="cta-row"><a href="/#directory">Browse the full supplier directory →</a></div>
</main>
{FOOTER}"""


def hub(sups: list[dict]) -> str:
    rows = []
    for c in COUNTRIES:
        n = sum(ships_to(s, c) for s in sups)
        rows.append(f'<a href="/suppliers/{c["slug"]}.html">{c["flag"]} {e(c["short"])} · {n} suppliers</a>')
    title = f"Research Peptide Suppliers by Country ({YEAR}) | ThePeptideRadar"
    desc = "Find research peptide suppliers that ship to your country: USA, Canada, UK, Australia, the Netherlands and Europe, with published COAs and testing labs compared."
    return f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"/>
<link rel="canonical" href="{BASE}/suppliers/"/>
<meta property="og:title" content="Research Peptide Suppliers by Country"/>
<meta property="og:description" content="{e(desc)}"/>
<meta property="og:url" content="{BASE}/suppliers/"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / Suppliers by country</div>
  <h1>Peptide Suppliers <em>by Country</em></h1>
  <p class="lead">Pick where you are. Each page lists the research peptide suppliers that ship there, local stores first, with their published COAs and testing labs.</p>
  <div class="countries">{"".join(rows)}</div>
  <div class="cta-row"><a href="/#directory">Browse the full supplier directory →</a></div>
</main>
{FOOTER}"""



def update_advertise_slots(sups: list[dict]) -> None:
    """Write live Featured-slot availability into advertise.html."""
    import re
    adv = ROOT / "advertise.html"
    html = adv.read_text(encoding="utf-8")
    chips = []
    for c in COUNTRIES:
        n = sum(1 for s in sups if s["featured"] and ships_to(s, c))
        left = max(0, 3 - n)
        cls = "slot full" if left == 0 else ("slot low" if left == 1 else "slot")
        label = "Full" if left == 0 else f"{left} of 3 left"
        chips.append(f'<span class="{cls}">{c["flag"]} {e(c["short"])} <b>{label}</b></span>')
    block = ("<!--SLOTS-START-->\n  <div class=\"slots\"><span class=\"slots-title\">Featured Country spots right now</span>"
             + "".join(chips) + "</div>\n  <!--SLOTS-END-->")
    html2 = re.sub(r"<!--SLOTS-START-->.*?<!--SLOTS-END-->", block, html, flags=re.S)
    if html2 != html:
        adv.write_text(html2, encoding="utf-8")


def main() -> None:
    sups = parse_suppliers()
    OUT.mkdir(exist_ok=True)
    for c in COUNTRIES:
        (OUT / f"{c['slug']}.html").write_text(page(c, sups, COUNTRIES), encoding="utf-8")
    (OUT / "index.html").write_text(hub(sups), encoding="utf-8")
    update_advertise_slots(sups)
    print(f"Rendered {len(COUNTRIES)} country pages + hub from {len(sups)} suppliers")


if __name__ == "__main__":
    main()
