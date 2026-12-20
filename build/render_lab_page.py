"""Render /lab-tested-peptide-vendors.html: suppliers grouped by the independent lab named on their COAs.

Lab detection reads each supplier's note, pitch, angle and description in index.html.
Usage:  python build/render_lab_page.py
"""
from __future__ import annotations

import json
import re

from render_countries import BASE, EXTRA_CSS, FOOTER, HEAD_ASSETS, NAV, ROOT, YEAR, e, parse_suppliers, vslug
from render_vendors import VCSS, js_map

PATH = "lab-tested-peptide-vendors.html"
LABS = [
    ("Janoshik", r"janoshik",
     "One of the most used labs for research peptides. Each report has a task number and a key you can check on janoshik.com/verify."),
    ("Freedom Diagnostics", r"freedom diagnostics",
     "US lab in Franklin, Tennessee. Suppliers often publish full panels from it: HPLC purity, identity, endotoxin and more."),
    ("ILS Laboratories", r"\bILS\b", "Independent lab named on HPLC purity reports from several US suppliers."),
    ("Vanguard Laboratory", r"vanguard", "Independent lab named on purity reports from several suppliers."),
    ("Chromate", r"chromate", "Independent testing lab named on supplier COAs."),
    ("Ethos Analytical", r"ethos", "Independent testing lab named on supplier COAs."),
    ("Cupel Laboratories", r"cupel", "Lab with a public verification portal for its reports."),
    ("MZ Biolabs", r"mz bio", "Independent testing lab named on supplier COAs."),
]


def main() -> None:
    sups = parse_suppliers()
    reasons, angles = js_map("reasons"), js_map("angles")
    groups: dict[str, list[dict]] = {name: [] for name, _, _ in LABS}
    unnamed: list[dict] = []
    for s in sups:
        text = " ".join([s["note"] or "", s.get("pitch") or "", reasons.get(s["name"], ""), angles.get(s["name"], "")])
        hits = [name for name, pat, _ in LABS if re.search(pat, text, re.I)]
        for h in hits:
            groups[h].append(s)
        if not hits and "3rd Party COA" in s["tags"]:
            unnamed.append(s)
    tested = {s["name"] for v in groups.values() for s in v} | {s["name"] for s in unnamed}

    def li(s: dict) -> str:
        return (f'<li><a href="/vendors/{vslug(s["name"])}.html">{e(s["name"])}</a>'
                f'<span style="color:var(--text3)"> · {s["flag"]} {e(s["country"])}{" · ★ Featured" if s["featured"] else ""}</span></li>')

    blocks = []
    for name, _, desc in LABS:
        rows = sorted(groups[name], key=lambda s: (not s["featured"], s["name"].lower()))
        if not rows:
            continue
        blocks.append(f'  <h2 class="section">{e(name)} ({len(rows)} suppliers)</h2>\n  <p style="color:var(--text2);max-width:720px">{e(desc)}</p>\n'
                      f'  <ul class="vlist">{"".join(li(s) for s in rows)}</ul>')
    if unnamed:
        rows = sorted(unnamed, key=lambda s: (not s["featured"], s["name"].lower()))
        blocks.append(f'  <h2 class="section">Third-party COAs, lab not named in our data ({len(rows)})</h2>\n'
                      '  <p style="color:var(--text2);max-width:720px">These suppliers publish third-party COAs, but our profile does not yet record the lab. Open the profile and check the lab name on the report.</p>\n'
                      f'  <ul class="vlist">{"".join(li(s) for s in rows)}</ul>')

    title = f"Third-Party Tested Peptide Vendors ({YEAR}), Sorted by Lab"
    desc = (f"{len(tested)} research peptide suppliers that publish third-party COAs, grouped by testing lab: "
            "Janoshik, Freedom Diagnostics, ILS, Vanguard and more. See who tests where.")
    faqs = [
        ("Which peptide vendors are Janoshik tested?",
         f"{len(groups['Janoshik'])} suppliers in the directory publish Janoshik reports, including "
         + ", ".join(s["name"] for s in groups["Janoshik"][:5]) + ". Check each report's key on janoshik.com/verify."),
        ("How do I know a peptide COA is real?",
         "Check that it names an independent lab, shows a lot number matching your vial and a test date, and that the lab confirms it "
         "through its own verification page when one exists."),
        ("Does a COA guarantee every vial?",
         "No. A COA shows the result for one tested sample. Match the lot number on your order to the report."),
    ]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": f"{BASE}/{PATH}", "description": desc},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    faq_html = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    html = f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"/>
<link rel="canonical" href="{BASE}/{PATH}"/>
<meta property="og:title" content="{e(title)}"/>
<meta property="og:description" content="{e(desc)}"/>
<meta property="og:url" content="{BASE}/{PATH}"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + VCSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / <a href="/vendors/">Suppliers</a> / Lab-tested</div>
  <h1>Third-party tested peptide vendors, <em>by lab</em></h1>
  <p class="lead">{len(tested)} of the {len(sups)} suppliers in the directory publish COAs from an independent lab. Here is who tests where, so you can compare suppliers that use the same lab. <a href="/methodology.html">How we check this data</a>.</p>
{chr(10).join(blocks)}
  <h2 class="section">Frequently Asked Questions</h2>
{faq_html}
</main>
{FOOTER}"""
    (ROOT / PATH).write_text(html, encoding="utf-8")
    print(f"Rendered {PATH}: {len(tested)} tested suppliers")


if __name__ == "__main__":
    main()
