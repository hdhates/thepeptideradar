"""Add an auto-generated "every supplier listing this compound" section to each peptide guide,
grouped by country, linking to vendor profiles and country pages. Idempotent (marker-based).

Usage:  python build/inject_directory_lists.py
"""
from __future__ import annotations

import re

from render_countries import COUNTRIES, ROOT, e, parse_suppliers, ships_to, vslug

START, END = "<!--DIRECTORY-START-->", "<!--DIRECTORY-END-->"
ANCHOR = '  <h2 class="section">Frequently Asked Questions</h2>'

ALIASES = {
    "bpc-157": {"BPC-157", "BPC-157 & TB-500 Blend"},
    "tb-500": {"TB-500", "Thymosin Beta-4", "BPC-157 & TB-500 Blend"},
    "ghk-cu": {"GHK-Cu", "Copper Peptide", "GHK-Cu / KPV Blend"},
    "retatrutide": {"Retatrutide", "GLP-3", "GLP-3 RT", "RT20"},
    "tirzepatide": {"Tirzepatide", "GLP-2 TRZ", "TR30"},
    "semaglutide": {"Semaglutide", "GLP-1 SM", "SK10"},
    "ipamorelin": {"Ipamorelin", "CJC-1295 / Ipamorelin", "CJC-1295 no DAC & Ipamorelin Blend", "Tesamorelin & Ipamorelin Blend"},
    "cjc-1295-ipamorelin": {"CJC-1295 / Ipamorelin", "CJC-1295 no DAC & Ipamorelin Blend", "CJC-1295", "CJC-1295 No DAC", "CJC-1295 DAC", "CJC-1295 + DAC"},
    "mots-c": {"MOTS-c", "MOTS-C"},
    "nad": {"NAD+", "NAD"},
    "tesamorelin": {"Tesamorelin", "Tesamorelin & Ipamorelin Blend"},
    "semax": {"Semax"}, "selank": {"Selank"}, "sermorelin": {"Sermorelin", "Mod GRF 1-29"},
    "pt-141": {"PT-141", "Bremelanotide"},
    "melanotan-ii": {"Melanotan II", "MT-2", "Melanotan 2"},
    "epithalon": {"Epithalon", "Epitalon"}, "aod-9604": {"AOD-9604"}, "ll-37": {"LL-37"},
    "igf-1-lr3": {"IGF-1 LR3"}, "ghrp-6": {"GHRP-6"}, "hexarelin": {"Hexarelin"},
    "thymosin-alpha-1": {"Thymosin Alpha-1", "Thymosin Alpha 1"},
}


FAST = re.compile(r"same[- ]day|\b24[- ]hour|within 24|\b1[- ]day|\b1-2 (business |working )?days|next[- ]day|dispatch within 1\b", re.I)
UK = next(c for c in COUNTRIES if c["slug"] == "united-kingdom")


def link(s: dict) -> str:
    return f'<a href="/vendors/{vslug(s["name"])}.html">{e(s["name"])}</a>'


def compare(name: str, sups: list[dict]) -> str:
    rows = sorted(sups, key=lambda s: (not s["featured"], "3rd Party COA" not in s["tags"], s["name"].lower()))[:12]
    tr = "".join(
        f'<tr><td>{link(s)}{" <span style=\"color:#ffc107\">★</span>" if s["featured"] else ""}</td><td>{s["flag"]} {e(s["country"])}</td>'
        f'<td>{"Yes, third-party" if "3rd Party COA" in s["tags"] else "Ask supplier"}</td>'
        f'<td>{e(s["shipping"]) if s["shipping"] and not s["shipping"].lower().startswith("see ") else "See profile"}</td></tr>'
        for s in rows)
    return ('  <div style="overflow-x:auto;margin:0 0 18px"><table style="width:100%;border-collapse:collapse;font-size:14px;min-width:560px">'
            '<thead><tr style="text-align:left;color:var(--text3);font-size:12px;text-transform:uppercase;letter-spacing:.5px">'
            '<th style="padding:8px 6px">Supplier</th><th style="padding:8px 6px">Based in</th><th style="padding:8px 6px">Public COAs</th><th style="padding:8px 6px">Shipping</th></tr></thead>'
            f'<tbody>{tr}</tbody></table></div>\n'
            '  <style>.dirsec td{padding:9px 6px;border-top:.5px solid var(--border);vertical-align:top}</style>\n')


def section(name: str, sups: list[dict]) -> str:
    total = len(sups)
    third = sum("3rd Party COA" in s["tags"] for s in sups)
    tested = [s for s in sups if "3rd Party COA" in s["tags"]]
    fast = [s for s in sups if FAST.search(s["shipping"] or "")]
    uk = [s for s in sups if ships_to(s, UK)]
    top = ", ".join(s["name"] for s in sorted(tested, key=lambda s: (not s["featured"], s["name"].lower()))[:3])
    faqs = [
        (f"What is the best place to buy {name}?",
         f"There is no single best store. Start with suppliers that publish third-party COAs matched to the batch you receive"
         + (f", such as {top}" if top else "") + f". {third} of the {total} {name} suppliers in the directory publish third-party reports."),
        (f"Which {name} suppliers ship fastest?",
         (f"{len(fast)} suppliers advertise same-day or next-day dispatch: " + ", ".join(s["name"] for s in fast[:6]) + "." ) if fast
         else "Few suppliers advertise same-day dispatch for this compound. Check each profile for current shipping times."),
        (f"Can I buy {name} in the UK?",
         (f"Yes. {len(uk)} suppliers in the directory ship {name} to the UK, including " + ", ".join(s["name"] for s in uk[:4]) + ".") if uk
         else f"None of the {name} suppliers in the directory currently list UK shipping."),
        (f"How do I check a {name} COA?",
         "Look for an independent lab name (for example Janoshik, Freedom Diagnostics or Vanguard), a lot number that matches your vial, "
         "a purity figure from HPLC and an identity check by mass spectrometry. Many labs offer a public verification page."),
    ]
    faq_html = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    extra = (f'  <h2 class="section">Best place to buy {e(name)}: suppliers compared</h2>\n'
             f'  <p style="color:var(--text2);font-size:15px;max-width:720px">The {min(12, total)} {e(name)} suppliers below are sorted with third-party-tested stores first. '
             f'Paid Featured placements are marked ★ and never change the data shown.</p>\n' + compare(name, sups))
    if uk:
        uk_sorted = sorted(uk, key=lambda s: (not s["featured"], "3rd Party COA" not in s["tags"], s["name"].lower()))
        local = [s for s in uk if s["country"] == "United Kingdom"]
        extra += (f'  <h2 class="section">Buying {e(name)} in the UK ({len(uk)} suppliers)</h2>\n'
                  f'  <p style="color:var(--text2);font-size:15px;max-width:720px">{len(uk)} {e(name)} suppliers in the directory ship to the United Kingdom'
                  + (f', and {len(local)} of them are based in the UK, which avoids customs checks and import delays' if local else '')
                  + '. Delivery times are the same across England, Scotland, Wales and Northern Ireland, whether you order to London, Birmingham, Manchester, Leeds or Glasgow. '
                  'Check that the COA names an independent lab before you order.</p>\n'
                  '  <ul style="columns:2 260px;font-size:14px;line-height:1.9;padding-left:18px">'
                  + "".join(f'<li>{link(s)}<span style="color:var(--text3)"> · {e(s["flag"])} {e(s["country"])}'
                            f'{" · third-party COAs" if "3rd Party COA" in s["tags"] else ""}{" · ★ Featured" if s["featured"] else ""}</span></li>' for s in uk_sorted)
                  + '</ul>\n  <p style="font-size:13px;margin:0 0 10px"><a href="/suppliers/united-kingdom.html">All research peptide suppliers shipping to the UK →</a></p>\n')
    if fast:
        extra += (f'  <h3 style="font-size:18px;margin:22px 0 8px">{e(name)} suppliers with fast shipping ({len(fast)})</h3>\n'
                  '  <ul style="columns:2 260px;font-size:14px;line-height:1.9;padding-left:18px">'
                  + "".join(f'<li>{link(s)}<span style="color:var(--text3)"> · {e(s["shipping"])}</span></li>' for s in fast) + "</ul>\n")
    blocks = []
    for c in COUNTRIES:
        rel = [s for s in sups if ships_to(s, c)]
        if not rel:
            continue
        rel.sort(key=lambda s: (not s["featured"], "3rd Party COA" not in s["tags"], s["name"].lower()))
        items = "".join(
            f'<li><a href="/vendors/{vslug(s["name"])}.html">{e(s["name"])}</a>'
            f'<span style="color:var(--text3)"> · {e(s["country"])}{" · third-party COAs" if "3rd Party COA" in s["tags"] else ""}{" · ★ Featured" if s["featured"] else ""}</span></li>'
            for s in rel)
        blocks.append(
            f'  <h3 style="font-size:18px;margin:22px 0 8px">{c["flag"]} {e(name)} suppliers shipping to {e(c["short"])} ({len(rel)})</h3>\n'
            f'  <ul style="columns:2 260px;font-size:14px;line-height:1.9;margin:0 0 6px;padding-left:18px">{items}</ul>\n'
            f'  <p style="font-size:13px;margin:0 0 10px"><a href="/suppliers/{c["slug"]}.html">All research peptide suppliers in {e(c["short"])} →</a></p>')
    return (f"{START}\n<div class=\"dirsec\">\n" + extra +
            f'  <h2 class="section">Every {e(name)} supplier in the directory ({total})</h2>\n'
            f'  <p style="color:var(--text2);font-size:15px;max-width:720px">{total} suppliers in ThePeptideRadar list {e(name)} in their catalog, '
            f'and {third} of them publish third-party COAs. They are grouped below by where they ship, with third-party-tested stores first. '
            f'Open a profile to see the testing lab, shipping times and the rest of the catalog.</p>\n'
            + "\n".join(blocks)
            + f'\n  <h3 style="font-size:18px;margin:26px 0 8px">Buying {e(name)}: quick answers</h3>\n' + faq_html
            + f"\n</div>\n  {END}\n")


def main() -> None:
    sups = parse_suppliers()
    n = 0
    counts: dict[str, int] = {}
    for page in sorted((ROOT / "peptides").glob("*.html")):
        if page.stem not in ALIASES:
            continue
        html = page.read_text(encoding="utf-8")
        html = re.sub(r"[ \t]*" + re.escape(START) + r".*?" + re.escape(END) + r"\n", "", html, flags=re.S)
        if ANCHOR not in html:
            continue
        match = [s for s in sups if ALIASES[page.stem] & set(s["peptides"])]
        if not match:
            page.write_text(html, encoding="utf-8")
            continue
        h1 = re.search(r"<h1>.*?<em>(.*?)</em>", html, re.S)
        name = re.sub(r"<[^>]+>", "", h1.group(1)) if h1 else page.stem
        html = html.replace(ANCHOR, section(name, match) + "\n" + ANCHOR, 1)
        html = re.sub(r'content="\d+ research peptide suppliers for', f'content="{len(match)} research peptide suppliers for', html)
        counts[page.stem] = len(match)
        page.write_text(html, encoding="utf-8")
        n += 1
    hubp = ROOT / "peptides" / "index.html"
    hh = hubp.read_text(encoding="utf-8")
    for slug, c in counts.items():
        hh = re.sub(r'(<a class="pcard" href="/peptides/' + re.escape(slug) + r'\.html">.*?<div class="count">)\d+ suppliers?(</div>)',
                    lambda m: f"{m.group(1)}{c} supplier{'s' if c != 1 else ''}{m.group(2)}", hh, count=1, flags=re.S)
    ng = hh.count('<a class="pcard"')
    hh = re.sub(r'<div class="badge">\d+\+? Guides Available</div>', f'<div class="badge">{ng} Guides Available</div>', hh)
    hh = re.sub(r'<div class="section-count">\d+\+? peptides · [^<]*</div>', f'<div class="section-count">{ng} peptides · {len(sups)} suppliers</div>', hh)
    hubp.write_text(hh, encoding="utf-8")
    home = ROOT / "index.html"
    h = home.read_text(encoding="utf-8")
    for slug, c in counts.items():
        h = re.sub(r'(<a href="/peptides/' + re.escape(slug) + r'\.html" class="gcard">.*?<div class="gcard-meta">)\d+ suppliers?(</div>)',
                   lambda m: f"{m.group(1)}{c} suppliers{m.group(2)}", h, count=1, flags=re.S)
    total = len(sups)
    # Crawlable links: noscript supplier names point to their profile pages
    def _link(m):
        nm = m.group(1)
        return f'<li><strong><a href="/vendors/{re.sub(r"[^a-z0-9]+", "-", nm.lower()).strip("-")}.html">{nm}</a></strong>'
    h = re.sub(r'<li><strong>(?!<a )([^<]+)</strong>', _link, h)
    h = re.sub(r'<span class="home-total">\d+</span>', f'<span class="home-total">{total}</span>', h)
    h = re.sub(r'Independent directory of \d+\+? research peptide suppliers', f'Independent directory of {total} research peptide suppliers', h)
    home.write_text(h, encoding="utf-8")
    print(f"Directory lists on {n} guides")


if __name__ == "__main__":
    main()
