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


def section(name: str, sups: list[dict]) -> str:
    total = len(sups)
    third = sum("3rd Party COA" in s["tags"] for s in sups)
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
    return (f"{START}\n"
            f'  <h2 class="section">Every {e(name)} supplier in the directory ({total})</h2>\n'
            f'  <p style="color:var(--text2);font-size:15px;max-width:720px">{total} suppliers in ThePeptideRadar list {e(name)} in their catalog, '
            f'and {third} of them publish third-party COAs. They are grouped below by where they ship, with third-party-tested stores first. '
            f'Open a profile to see the testing lab, shipping times and the rest of the catalog.</p>\n'
            + "\n".join(blocks) + f"\n  {END}\n")


def main() -> None:
    sups = parse_suppliers()
    n = 0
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
        page.write_text(html, encoding="utf-8")
        n += 1
    print(f"Directory lists on {n} guides")


if __name__ == "__main__":
    main()
