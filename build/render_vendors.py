"""Render one profile page per supplier (/vendors/<slug>.html) plus the /vendors/ hub,
from the `suppliers` array and the angles/reasons maps in index.html.

Usage:  python build/render_vendors.py
"""
from __future__ import annotations

import json
import re

from render_countries import (BASE, COUNTRIES, EXTRA_CSS, FOOTER, GUIDES, HEAD_ASSETS, NAV, ROOT, YEAR,
                              card, e, parse_suppliers, ships_to)

OUT = ROOT / "vendors"
SRC = (ROOT / "index.html").read_text(encoding="utf-8")

GUIDE_SLUGS = {g.stem for g in (ROOT / "peptides").glob("*.html") if g.stem != "index"}
PEP_TO_GUIDE = {
    "BPC-157": "bpc-157", "TB-500": "tb-500", "GHK-Cu": "ghk-cu", "NAD+": "nad", "Retatrutide": "retatrutide",
    "Tirzepatide": "tirzepatide", "Semaglutide": "semaglutide", "Ipamorelin": "ipamorelin", "MOTS-c": "mots-c",
    "Tesamorelin": "tesamorelin", "Semax": "semax", "Selank": "selank", "AOD-9604": "aod-9604",
    "CJC-1295 / Ipamorelin": "cjc-1295-ipamorelin", "Epithalon": "epithalon", "Epitalon": "epithalon",
    "GHRP-6": "ghrp-6", "Hexarelin": "hexarelin", "IGF-1 LR3": "igf-1-lr3", "LL-37": "ll-37",
    "Melanotan II": "melanotan-ii", "PT-141": "pt-141", "Sermorelin": "sermorelin",
    "Thymosin Alpha-1": "thymosin-alpha-1",
}

VCSS = ("<style>.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:0 0 36px}"
        ".fact{background:var(--bg2);border:0.5px solid var(--border);border-radius:12px;padding:14px 16px}"
        ".fact b{display:block;font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--text3);margin-bottom:6px}"
        ".fact span{font-size:15px;color:var(--text)}.chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 36px}"
        ".chips a,.chips span{background:var(--bg2);border:0.5px solid var(--border);border-radius:8px;padding:6px 12px;font-size:14px;color:var(--text)}"
        ".chips a{border-color:rgba(78,207,122,.45)}.visit{display:inline-block;background:var(--green);color:#0a0a0f;font-weight:700;"
        "padding:12px 22px;border-radius:10px;margin:4px 0 32px}.owner{border:1px dashed rgba(255,193,7,.45);border-radius:14px;"
        "padding:18px 20px;margin:40px 0}.owner a{color:#ffc107;font-weight:700}.vlist{columns:3 220px;font-size:15px;line-height:2}"
        "</style>")


def js_map(name: str) -> dict:
    i = SRC.index(f"var {name}={{")
    body = SRC[i:SRC.index("\n  };", i)]
    out = {}
    for k, v in re.findall(r"^\s*'((?:[^'\\]|\\.)*)':'((?:[^'\\]|\\.)*)'", body, re.M):
        out[k.replace("\\'", "'")] = v.replace("\\'", "'")
    return out


def badge_html(sl: str, featured: bool) -> str:
    kind = "featured" if featured else "listed"
    alt = ("Featured" if featured else "Listed") + " on ThePeptideRadar"
    return (f'<a href="{BASE}/vendors/{sl}.html" target="_blank" rel="noopener">'
            f'<img src="{BASE}/badge/{kind}.svg" alt="{alt}" width="220" height="56"></a>')


def update_badge_page(sups: list[dict]) -> None:
    page = ROOT / "badge.html"
    html = page.read_text(encoding="utf-8")
    opts = "".join(f'<option value="{slug(s["name"])}|{int(s["featured"])}">{e(s["name"])}</option>'
                   for s in sorted(sups, key=lambda s: s["name"].lower()))
    block = ("<!--PICKER-START-->\n"
             '  <h2 class="section">Get your personal badge code</h2>\n'
             '  <p>Pick your company. The badge links to your own profile page, which helps researchers find your COAs and shipping details.</p>\n'
             f'  <select id="bp" style="width:100%;max-width:420px;padding:10px;border-radius:10px;background:var(--bg2);color:var(--text);border:.5px solid var(--border);font-size:15px"><option value="">Choose your company…</option>{opts}</select>\n'
             '  <p id="bpimg" style="margin:14px 0"></p>\n'
             '  <pre id="bpcode" style="white-space:pre-wrap;word-break:break-all;background:rgba(255,255,255,.04);border:.5px solid rgba(255,255,255,.12);border-radius:10px;padding:14px;font-size:13px;display:none"></pre>\n'
             '  <script>document.getElementById("bp").addEventListener("change",function(){var v=this.value.split("|");if(!v[0])return;'
             'var k=v[1]==="1"?"featured":"listed",a=(k==="featured"?"Featured":"Listed")+" on ThePeptideRadar";'
             f'var c=\'<a href="{BASE}/vendors/\'+v[0]+\'.html" target="_blank" rel="noopener"><img src="{BASE}/badge/\'+k+\'.svg" alt="\'+a+\'" width="220" height="56"></a>\';'
             'var p=document.getElementById("bpcode");p.textContent=c;p.style.display="block";'
             'document.getElementById("bpimg").innerHTML=\'<img src="/badge/\'+k+\'.svg" width="220" height="56" alt="">\';});</script>\n'
             "  <!--PICKER-END-->")
    if "<!--PICKER-START-->" in html:
        html = re.sub(r"<!--PICKER-START-->.*?<!--PICKER-END-->", lambda m: block, html, flags=re.S)
    else:
        html = html.replace('  <h2 class="section">Listed badge</h2>', block + '\n  <h2 class="section">Listed badge</h2>', 1)
    page.write_text(html, encoding="utf-8")


ALIAS_KEY = {"copperpeptide": "ghkcu", "tb500": "tb500", "thymosinbeta4": "tb500", "glow": "glow70blend",
             "glow70": "glow70blend", "klow": "klowblend", "klow80": "klowblend"}


def dedupe(names: list[str]) -> list[str]:
    """Collapse spelling variants (MOTS-c/MOTS-C, NAD/NAD+, GHK-Cu/Copper Peptide) to one display name."""
    out: dict[str, str] = {}
    for n in names:
        k = re.sub(r"[^a-z0-9]", "", n.lower())
        k = ALIAS_KEY.get(k, k)
        if k not in out or (n in PEP_TO_GUIDE and out[k] not in PEP_TO_GUIDE):
            out[k] = n
    return list(out.values())


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def domain(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/").split("/")[0]


def page(s: dict, sups: list[dict], angles: dict, reasons: dict) -> str:
    sl = slug(s["name"])
    url = f"{BASE}/vendors/{sl}.html"
    angle = angles.get(s["name"], "")
    about = reasons.get(s["name"]) or s["pitch"] or s["note"] or f"{s['name']} is a research peptide supplier based in {s['country']}."
    third = "3rd Party COA" in s["tags"]
    peps = dedupe(s["peptides"])
    updated = s.get("verifiedDate") or "2026-12"
    upd_txt = {"01":"January","02":"February","03":"March","04":"April","05":"May","06":"June","07":"July","08":"August","09":"September","10":"October","11":"November","12":"December"}[updated[5:7]] + " " + updated[:4]
    countries = sorted(set(s["shipsTo"]) | {s["country"]})
    ships = ", ".join(countries)
    coa_text = ("Yes. The supplier publishes third-party certificates of analysis; check that the lot number matches your order."
                if third else ("The supplier publishes batch certificates, but we have not confirmed the issuing lab is independent. Check the lab name and lot number on each report." if "COA Available" in s["tags"] else "Lab reports are not shown publicly in our data. Ask the supplier for a batch-matched certificate before ordering."))
    title = f"Is {s['name']} Legit? COAs, Lab Tests & Shipping ({YEAR})"
    if len(title) <= 45:
        title += " | ThePeptideRadar"
    desc = (f"{s['name']} ({domain(s['url'])}) checked: {angle or 'research peptide supplier'}. "
            f"Ships to {ships}. COAs, testing lab and catalog" + (" in one place." if s["featured"] else ", plus alternatives.")) [:300]
    faqs = [
        (f"Is {s['name']} legit?",
         f"{s['name']} is listed on ThePeptideRadar with the data it publishes: {('third-party COAs' if third else 'no public third-party COAs in our data')}, based in {s['country']}. "
         "We do not test products ourselves. Check that any certificate names an independent lab and matches your batch."),
        (f"Where does {s['name']} ship?", f"Based in {s['country']}, it ships to: {ships}. " + (s["shipping"] + "." if s["shipping"] else "")),
        (f"Does {s['name']} publish COAs?", coa_text),
        (f"What does {s['name']} sell?",
         f"Compounds listed include {', '.join(peps[:12])}." if peps else "See the supplier's site for its current catalog."),
    ]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
    org_ld = {"@context": "https://schema.org", "@type": "Organization", "name": s["name"], "url": s["url"],
              "description": about, "address": {"@type": "PostalAddress", "addressCountry": s["country"]}}
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Suppliers", "item": BASE + "/vendors/"},
        {"@type": "ListItem", "position": 3, "name": s["name"], "item": url}]}
    if s["featured"]:
        href = s["url"] + ("&" if "?" in s["url"] else "?") + "utm_source=thepeptideradar&utm_medium=referral&utm_campaign=featured"
        rel = "noopener sponsored"
    else:
        href, rel = s["url"], ("noopener sponsored" if "ref=" in s["url"] else "noopener noreferrer nofollow")
    chips = "".join(
        f'<a href="/peptides/{PEP_TO_GUIDE[p]}.html">{e(p)}</a>' if PEP_TO_GUIDE.get(p) in GUIDE_SLUGS else f"<span>{e(p)}</span>"
        for p in peps)
    home_c = next((c for c in COUNTRIES if s["country"] in c["match"]), None)
    pool = [o for o in sups if o["name"] != s["name"] and home_c and ships_to(o, home_c)]
    pool.sort(key=lambda o: (not o["featured"], "3rd Party COA" not in o["tags"], o["name"].lower()))
    alts = pool[:6]
    alt_html = ("  <h2 class=\"section\">Alternatives to " + e(s["name"]) + "</h2>\n  <div class=\"grid\">\n"
                + "\n".join(card(o, s["country"]) for o in alts) + "\n  </div>\n") if alts and not s["featured"] else ""
    country_link = f'<a href="/suppliers/{home_c["slug"]}.html">{home_c["flag"]} All suppliers in {e(home_c["short"])}</a>' if home_c else ""
    top_badge = ('<span class="badge" style="background:#ffc107">★ Featured · paid placement</span>' if s["featured"] else "")
    facts = [("Based in", f"{s['flag']} {s['country']}"), ("Ships to", ships),
             ("Shipping", s["shipping"] or "See supplier site"),
             ("Lab testing", "Third-party COAs published" if third else ("Batch COAs published (lab not confirmed independent)" if "COA Available" in s["tags"] else "Ask the supplier for lab reports")),
             ]
    if s["promo"]:
        facts.append(("Current offer", s["promo"]))
    facts_html = "".join(f'<div class="fact"><b>{e(k)}</b><span>{e(v)}</span></div>' for k, v in facts)
    faq_html = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faqs)
    badge = "featured" if s["featured"] else "listed"
    badge_alt = ("Featured" if s["featured"] else "Listed") + " on ThePeptideRadar"
    badge_code = badge_html(sl, s["featured"])
    norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
    note = f"<p>{e(s['note'])}</p>" if s["note"] and norm(s["note"])[:40] not in norm(about) and norm(about)[:40] not in norm(s["note"]) else ""
    return f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:title" content="{e(s['name'])}: COAs, Lab Testing &amp; Shipping"/>
<meta property="og:description" content="{e(desc)}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta property="og:type" content="website"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="google" content="notranslate"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
<script type="application/ld+json">{json.dumps(org_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumb_ld, ensure_ascii=False)}</script>
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + VCSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / <a href="/vendors/">Suppliers</a> / {e(s["name"])}</div>
  {top_badge}
  <h1>{e(s["name"])} <em>COAs, Testing &amp; Shipping</em></h1>
  <p class="lead">{e(angle or s["note"] or "Research peptide supplier")}. Independent summary of what {e(s["name"])} publishes: testing, COAs, shipping and catalog.</p>
  <p style="font-size:13px;color:var(--text3);margin:-8px 0 20px">Last updated: {upd_txt} · <a href="/methodology.html" style="color:var(--green)">How we check supplier data</a></p>
  <div class="facts">{facts_html}</div>
  <a class="visit" href="{e(href)}" target="_blank" rel="{rel}">Visit {e(domain(s["url"]))} →</a>
  <a class="mvisit{' gold' if s['featured'] else ''}" href="{e(href)}" target="_blank" rel="{rel}">Visit {e(s["name"])} →</a>
  <div class="intro">
    <h2>About {e(s["name"])}</h2>
    <p>{e(about)}</p>
    {note}
    <p>ThePeptideRadar is an independent directory, not a vendor. We summarize what each supplier publishes so you can check it yourself. Products are sold for laboratory research use only.</p>
  </div>
  <h2 class="section">Compounds listed</h2>
  <div class="chips">{chips or "<span>See supplier site</span>"}</div>
{alt_html}
  <div class="countries">{country_link}<a href="/vendors/">All suppliers A to Z</a><a href="/lab-tested-peptide-vendors.html">Lab-tested vendors by lab</a></div>
  <h2 class="section">Frequently Asked Questions</h2>
{faq_html}
  <div class="owner"><b>Is this your company?</b> Your listing is free. Add your badge so researchers can check your profile, and <a href="/contact.html">send us corrections</a> with a link to where you publish them.
    <div style="margin-top:14px;font-size:14px;color:var(--text2)">Paste this into your footer or COA page:</div>
    <p style="margin:10px 0"><img src="/badge/{badge}.svg" alt="{badge_alt}" width="220" height="56" loading="lazy"></p>
    <pre style="white-space:pre-wrap;word-break:break-all;background:rgba(255,255,255,.04);border:.5px solid rgba(255,255,255,.12);border-radius:10px;padding:12px;font-size:12px;margin:0">{e(badge_code)}</pre>
    <div style="margin-top:12px;font-size:13px;color:var(--text3)">Want to appear first on your country page? <a href="/advertise.html">Featured placements</a> are available.</div>
  </div>
</main>
<script>(function(){{var b=document.querySelector('.mvisit'),v=document.querySelector('.visit');if(!b||!v||!('IntersectionObserver' in window))return;new IntersectionObserver(function(x){{b.classList.toggle('show',!x[0].isIntersecting&&x[0].boundingClientRect.top<0);}}).observe(v);}})();</script>
{FOOTER}"""


def hub(sups: list[dict]) -> str:
    items = "".join(f'<li><a href="/vendors/{slug(s["name"])}.html">{s["flag"]} {e(s["name"])}</a></li>'
                    for s in sorted(sups, key=lambda s: s["name"].lower()))
    title = f"All Research Peptide Suppliers A to Z ({YEAR}) | ThePeptideRadar"
    desc = f"Profiles of {len(sups)} research peptide suppliers: where they ship, whether they publish COAs, testing labs and catalogs."
    return f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"/>
<link rel="canonical" href="{BASE}/vendors/"/>
<meta property="og:title" content="All Research Peptide Suppliers A to Z"/>
<meta property="og:description" content="{e(desc)}"/>
<meta property="og:url" content="{BASE}/vendors/"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
{HEAD_ASSETS.replace("</head>", EXTRA_CSS + VCSS + "\n</head>")}
<body>
{NAV}
<main>
  <div class="crumb"><a href="/">Home</a> / Suppliers A to Z</div>
  <h1>Research Peptide Suppliers <em>A to Z</em></h1>
  <p class="lead">{len(sups)} supplier profiles with shipping countries, published COAs and catalogs. Looking by location instead? <a href="/suppliers/">Browse by country</a>. Or see <a href="/lab-tested-peptide-vendors.html">third-party tested vendors by lab</a>.</p>
  <ul class="vlist">{items}</ul>
</main>
{FOOTER}"""


def main() -> None:
    sups = parse_suppliers()
    angles, reasons = js_map("angles"), js_map("reasons")
    OUT.mkdir(exist_ok=True)
    keep = set()
    for s in sups:
        f = OUT / f"{slug(s['name'])}.html"
        f.write_text(page(s, sups, angles, reasons), encoding="utf-8")
        keep.add(f.name)
    for old in OUT.glob("*.html"):
        if old.name != "index.html" and old.name not in keep:
            old.unlink()
    (OUT / "index.html").write_text(hub(sups), encoding="utf-8")
    update_badge_page(sups)
    print(f"Rendered {len(sups)} vendor pages + hub")


if __name__ == "__main__":
    main()
