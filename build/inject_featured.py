"""Insert a 'Featured supplier' block on every peptide guide whose compound a
Featured supplier carries. Re-runnable: replaces the block between markers.

Featured links carry UTM tags (so suppliers see our traffic in their own
analytics) and rel="sponsored" (required by Google for paid links).
"""
import html
import re
from pathlib import Path

from render_countries import parse_suppliers, ROOT

START, END = "<!--FEATURED-START-->", "<!--FEATURED-END-->"
UTM = "utm_source=thepeptideradar&utm_medium=referral&utm_campaign=featured"

ALIASES = {
    "nad": ["nad"],
    "melanotan-ii": ["melanotan2", "melanotanii", "mt2"],
    "cjc-1295-ipamorelin": ["cjc1295ipamorelin", "cjc1295nodacipamorelin"],
    "pt-141": ["pt141", "bremelanotide"],
    "tb-500": ["tb500", "thymosinbeta4"],
    "ghk-cu": ["ghkcu", "copperpeptide"],
    "thymosin-alpha-1": ["thymosinalpha1"],
    "igf-1-lr3": ["igf1lr3"],
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def utm(url: str) -> str:
    return url + ("&" if "?" in url else "?") + UTM


def block(sups: list[dict], compound: str) -> str:
    e = html.escape
    cards = []
    for s in sups:
        cards.append(
            f'    <div class="card" style="border-color:rgba(255,193,7,.45);background:linear-gradient(145deg,rgba(255,193,7,.06),transparent 60%)">\n'
            f'      <div style="color:#ffc107;font-size:10px;font-weight:800;letter-spacing:.8px;text-transform:uppercase;margin-bottom:6px">★ Featured · paid placement</div>\n'
            f'      <div class="card-name">{s["flag"]} {e(s["name"])}</div>\n'
            f'      <div class="card-meta">{e(s["country"])}{" · " + e(s["shipping"]) if s["shipping"] else ""}</div>\n'
            + (f'      <div class="card-note">{e(s["note"])}</div>\n' if s["note"] else "")
            + f'      <a class="card-cta" href="{e(utm(s["url"]))}" target="_blank" rel="noopener sponsored">Visit {e(s["name"])} →</a>\n'
            f'    </div>')
    return (f'{START}\n  <div class="grid" style="margin-bottom:18px">\n' + "\n".join(cards)
            + f'\n  </div>\n  {END}\n')


def main() -> None:
    feat = [s for s in parse_suppliers() if s["featured"]]
    done = 0
    for page in sorted((ROOT / "peptides").glob("*.html")):
        if page.stem == "index":
            continue
        src = page.read_text(encoding="utf-8")
        src = re.sub(r"[ \t]*" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", src, flags=re.S)
        m = re.search(r"<h1>Where to Buy <em>(.*?)</em>", src)
        if not m:
            continue
        keys = ALIASES.get(page.stem, [norm(m.group(1))])
        match = [s for s in feat if any(k in norm(p) for p in s["peptides"] for k in keys)]
        if match:
            h2 = re.search(r'<h2 class="section">[^<]*Suppliers</h2>\s*<p[^>]*>.*?</p>\n', src, re.S)
            if h2:
                src = src[:h2.end()] + "  " + block(match, m.group(1)) + src[h2.end():]
                done += 1
        page.write_text(src, encoding="utf-8")
    print(f"Featured block on {done} guides ({len(feat)} featured suppliers)")


if __name__ == "__main__":
    main()
