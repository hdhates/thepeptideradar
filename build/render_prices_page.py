"""Render /peptide-prices.html: single-vial prices compared across listed suppliers.

Reads data/prices.json. Only suppliers listed in index.html are shown. No currency conversion:
each peptide table is grouped by currency and sorted by price.
Usage:  python build/render_prices_page.py
"""
from __future__ import annotations

import json
from datetime import date

from render_countries import BASE, EXTRA_CSS, FOOTER, HEAD_ASSETS, NAV, ROOT, YEAR, e, parse_suppliers, vslug
from render_vendors import VCSS

PATH = "peptide-prices.html"
PRODUCTS = [
    ("BPC-157 10mg", "BPC-157 (10 mg vial)", "bpc-157"),
    ("TB-500 10mg", "TB-500 (10 mg vial)", "tb-500"),
    ("GHK-Cu 50mg", "GHK-Cu (50 mg vial)", "ghk-cu"),
    ("Retatrutide 10mg", "Retatrutide (10 mg vial)", "retatrutide"),
]
CUR_ORDER = ["USD", "CAD", "EUR", "GBP", "AUD"]
SYM = {"USD": "$", "CAD": "C$", "EUR": "€", "GBP": "£", "AUD": "A$"}
CSS = """<style>
.ptable{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:15px}
.ptable th,.ptable td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--border,#e5e5e5)}
.ptable th{font-size:13px;color:var(--text3);font-weight:600}
.ptable td.p{font-variant-numeric:tabular-nums;white-space:nowrap}
.sale{display:inline-block;margin-left:6px;font-size:11px;padding:1px 6px;border-radius:8px;background:#fde68a;color:#78350f}
.cheap{font-weight:700}
.pnote{color:var(--text2);font-size:14px}
</style>"""


def fmt(cur: str, v: float) -> str:
    s = f"{v:,.2f}".rstrip("0").rstrip(".") if v == int(v) else f"{v:,.2f}"
    return f"{SYM.get(cur, cur + ' ')}{s}"


def main() -> None:
    data = json.loads((ROOT / "data" / "prices.json").read_text(encoding="utf-8"))
    sups = {s["name"]: s for s in parse_suppliers()}
    rows = {n: d for n, d in data["prices"].items() if n in sups}
    collected = max(d.get("collected", data["collected"]) for d in rows.values())
    month = date.fromisoformat(collected).strftime("%B %Y")

    def link(n: str) -> str:
        return f'<a href="/vendors/{vslug(n)}.html">{e(n)}</a>'

    blocks, cheapest_txt = [], []
    for key, label, guide in PRODUCTS:
        entries = [(n, d) for n, d in rows.items() if isinstance(d.get(key), (int, float))]
        if not entries:
            continue
        trs = []
        for cur in CUR_ORDER:
            grp = sorted([x for x in entries if x[1]["cur"] == cur], key=lambda x: x[1][key])
            for i, (n, d) in enumerate(grp):
                sale = '<span class="sale">sale</span>' if key in d.get("sale_items", []) or d.get("sale") else ""
                cls = ' class="p cheap"' if i == 0 and len(grp) > 1 else ' class="p"'
                trs.append(f'<tr><td>{link(n)} <span style="color:var(--text3)">{sups[n]["flag"]}</span></td>'
                           f'<td{cls}>{fmt(cur, d[key])}{sale}</td><td>{cur}</td></tr>')
            if grp and cur == "USD":
                cheapest_txt.append(f"{label.split(' (')[0]}: {grp[0][0]} at {fmt(cur, grp[0][1][key])}")
        guide_link = f' <a href="/peptides/{guide}.html">{e(label.split(" (")[0])} supplier guide</a>.' if (ROOT / "peptides" / f"{guide}.html").exists() else ""
        blocks.append(f'  <h2 class="section">{e(label)}: {len(entries)} suppliers</h2>\n'
                      f'  <p class="pnote">Lowest price per currency in bold.{guide_link}</p>\n'
                      f'  <table class="ptable"><thead><tr><th>Supplier</th><th>Price</th><th>Currency</th></tr></thead>'
                      f'<tbody>{"".join(trs)}</tbody></table>')

    notes = sorted((n, d) for n, d in rows.items() if d.get("note"))
    notes_html = "".join(f"<li>{link(n)}: {e(d['note'])}</li>" for n, d in notes)
    private = [n for n, d in rows.items() if d.get("private")]

    title = f"Research Peptide Prices Compared ({YEAR}): BPC-157, TB-500, GHK-Cu, Retatrutide"
    desc = (f"Single-vial prices from {len(rows)} listed research peptide suppliers, checked {month}. "
            "BPC-157, TB-500, GHK-Cu and Retatrutide side by side, sales flagged, no affiliate links.")
    faqs = [
        ("Who sells the cheapest BPC-157?",
         "In our last check, " + (next((t for t in cheapest_txt if t.startswith("BPC")), "see the table")) +
         " (USD). Compare the COA and lab before price alone."),
        ("Why are prices not converted to one currency?",
         "Exchange rates move and suppliers charge in their own currency, so we show each price as listed and group by currency."),
        ("How often are prices checked?",
         f"We collect list prices by hand from supplier sites. This table was last checked in {month}. Prices change often, so confirm on the supplier site."),
        ("Why are some names different on supplier sites?",
         "Some suppliers list Retatrutide under code names such as GLP-3 RT, GLP3-RT, 6A-RT, RT3 or Reta-GLP 3. We map them to the same product here."),
    ]
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": f"{BASE}/{PATH}",
           "description": desc, "dateModified": collected},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    faq_html = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    private_html = (f'  <p class="pnote">Prices not public: {", ".join(link(n) for n in private)} (catalog behind an account gate).</p>\n'
                    if private else "")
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
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + VCSS + CSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / <a href="/vendors/">Suppliers</a> / Prices</div>
  <h1>Research peptide prices, <em>compared</em></h1>
  <p class="lead">Single-vial list prices from {len(rows)} suppliers in the directory, collected by hand from their sites (last check: {month}). Sale prices are flagged. Price is only one part of the picture: check the <a href="/lab-tested-peptide-vendors.html">lab behind the COA</a> too. <a href="/methodology.html">How we check data</a>.</p>
{private_html}{chr(10).join(blocks)}
  <h2 class="section">Notes per supplier</h2>
  <ul class="pnote">{notes_html}</ul>
  <p class="pnote">Supplier and want your prices listed or corrected? Email <a href="mailto:peptideradar@gmail.com">peptideradar@gmail.com</a>.</p>
  <h2 class="section">Frequently Asked Questions</h2>
{faq_html}
</main>
{FOOTER}"""
    (ROOT / PATH).write_text(html, encoding="utf-8")
    print(f"Rendered {PATH}: {len(rows)} suppliers with prices")


if __name__ == "__main__":
    main()
