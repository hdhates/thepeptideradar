"""Render /about.html, /contact.html and /methodology.html with the shared site shell.

Usage:  python build/render_static_pages.py
"""
from __future__ import annotations

import json

from render_countries import BASE, FOOTER, HEAD_ASSETS, NAV, ROOT, parse_suppliers

EMAIL = "peptideradar@gmail.com"
ORG = {"@type": "Organization", "@id": BASE + "/#org", "name": "ThePeptideRadar", "url": BASE + "/",
       "email": EMAIL, "logo": BASE + "/logo-512.png"}
PERSON = {"@type": "Person", "@id": BASE + "/about.html#hugo", "name": "Hugo", "jobTitle": "Founder and editor",
          "address": {"@type": "PostalAddress", "addressLocality": "Montréal", "addressRegion": "QC", "addressCountry": "CA"},
          "worksFor": {"@id": BASE + "/#org"}}

CSS = ("<style>main.static{max-width:760px;margin:0 auto;padding:110px 24px 60px;line-height:1.75;font-size:16px}"
       "main.static h1{font-size:clamp(30px,5vw,42px);line-height:1.15;margin:0 0 18px}main.static h2{font-size:22px;margin:40px 0 12px}"
       "main.static p,main.static li{color:var(--text2)}main.static a{color:var(--green)}main.static ul{padding-left:20px}"
       "main.static .lead{font-size:18px;color:var(--text)}.cbox{background:var(--bg2);border:.5px solid var(--border);border-radius:14px;padding:20px 22px;margin:24px 0}"
       ".cform label{display:block;font-size:13px;color:var(--text3);margin:14px 0 6px}.cform input,.cform select,.cform textarea{width:100%;box-sizing:border-box;"
       "background:var(--bg);border:.5px solid var(--border);border-radius:10px;padding:12px;color:var(--text);font:inherit}"
       ".cform button{margin-top:18px;background:var(--green);color:#0a0a0f;font-weight:700;border:0;border-radius:10px;padding:12px 22px;cursor:pointer}</style>")


def shell(path: str, title: str, desc: str, body: str, ld: list[dict]) -> str:
    url = f"{BASE}/{path}"
    lds = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f"""<!DOCTYPE html>
<html lang="en" translate="no">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>{title}</title>
<meta name="description" content="{desc}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:title" content="{title}"/>
<meta property="og:description" content="{desc}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{BASE}/og-image.png"/>
<meta property="og:type" content="website"/>
<meta name="twitter:card" content="summary_large_image"/>
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"/>
<link rel="icon" type="image/x-icon" href="/favicon.ico"/>
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"/>
{lds}
{HEAD_ASSETS.replace("</head>", CSS + "\n</head>")}
<body>
{NAV}
<main class="static">
{body}
</main>
{FOOTER}"""


def about(n: int) -> str:
    body = f"""  <h1>About ThePeptideRadar</h1>
  <p class="lead">ThePeptideRadar is an independent directory of research peptide suppliers. It lists {n} suppliers by country and by compound, with what each one publishes about lab testing, COAs and shipping.</p>
  <h2>Who runs it</h2>
  <p>The site is run by Hugo, based in Montréal, Québec. I started it because comparing peptide suppliers meant digging through Reddit threads, Discord screenshots and COA PDFs with no way to tell which lab was real. The goal is one place where you can see, for each supplier, which lab tested its products and whether you can check that report yourself.</p>
  <p>You can reach me directly at <a href="mailto:{EMAIL}">{EMAIL}</a> or through the <a href="/contact.html">contact page</a>.</p>
  <h2>How the site makes money</h2>
  <p>Listing in the directory is free. Suppliers can pay for one thing: a Featured placement at the top of country pages and matching guides, always marked with ★ Featured. Some suppliers also run affiliate programs; when we join one, the link may earn us a commission, and it never changes a supplier's position or data. The plans are public on the <a href="/advertise.html">For Suppliers page</a>.</p>
  <h2>What money can't buy</h2>
  <p>Paying does not change a supplier's data. The lab named on its COAs, whether those COAs are public, its shipping countries and any warning on its card stay the same whether it pays or not. A paid supplier gets a better position, not a better description. We also refuse suppliers that sell SARMs, and we flag prescription products such as HGH or hCG on the card.</p>
  <p>How we collect and check that data is explained on the <a href="/methodology.html">methodology page</a>.</p>
  <h2>What this site is not</h2>
  <p>We don't sell peptides and we don't test products ourselves. Nothing here is medical advice. Products listed are sold by third parties for laboratory research use only. See the <a href="/disclaimer.html">disclaimer</a>.</p>"""
    ld = [{"@context": "https://schema.org", "@type": "AboutPage", "url": BASE + "/about.html",
           "mainEntity": {**ORG, "founder": PERSON}}]
    return shell("about.html", "About ThePeptideRadar: Who Runs the Directory",
                 "Who runs ThePeptideRadar, how the directory makes money with labelled Featured placements, and why suppliers can't pay to change their data.",
                 body, ld)


def contact() -> str:
    body = f"""  <h1>Contact</h1>
  <p class="lead">Questions about a listing, a correction, or a supplier we should add? Write to us.</p>
  <div class="cbox">
    <p style="margin:0"><b>Email:</b> <a href="mailto:{EMAIL}">{EMAIL}</a><br>Replies usually within one business day (Eastern time).</p>
  </div>
  <p>Suppliers: to get listed for free, use the <a href="/#signup">listing form</a>. For paid placements see <a href="/advertise.html">For Suppliers</a>. If your card has a mistake, send the correct information with a link to the page where you publish it and we'll update it.</p>
  <form class="cform" action="https://formspree.io/f/mrerdbrz" method="POST">
    <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
    <input type="hidden" name="_subject" value="Contact page message">
    <label for="c-name">Name</label><input id="c-name" name="name" required>
    <label for="c-email">Email</label><input id="c-email" type="email" name="email" required>
    <label for="c-subject">Subject</label>
    <select id="c-subject" name="subject"><option>Question</option><option>Listing correction</option><option>Suggest a supplier</option><option>Advertising</option><option>Other</option></select>
    <label for="c-msg">Message</label><textarea id="c-msg" name="message" rows="6" required></textarea>
    <button type="submit">Send message</button>
  </form>"""
    ld = [{"@context": "https://schema.org", "@type": "ContactPage", "url": BASE + "/contact.html", "mainEntity": ORG}]
    return shell("contact.html", "Contact ThePeptideRadar", "Contact ThePeptideRadar about a listing, a correction, a supplier to add or advertising. Email " + EMAIL + ".", body, ld)


def methodology() -> str:
    body = """  <h1>How We Check Supplier Data</h1>
  <p class="lead">Every card and profile on ThePeptideRadar summarizes what a supplier publishes. This page explains what we record, how we check it, and what a paying supplier can and can't change.</p>
  <h2>What we record for each supplier</h2>
  <ul>
    <li><b>Third-party COAs:</b> whether certificates of analysis are public, and whether they come from an independent lab rather than the supplier itself.</li>
    <li><b>Testing lab:</b> the lab named on the reports (for example Janoshik, Freedom Diagnostics, Vanguard Laboratory, Ethos Analytical) and whether reports carry a verification key or link.</li>
    <li><b>Test dates and batches:</b> whether reports show a batch or lot number and a test date, so you can match them to what you receive.</li>
    <li><b>Extra testing:</b> endotoxin, heavy metals, sterility or identity (LC-MS) results when the supplier publishes them.</li>
    <li><b>Shipping:</b> where the supplier is based, which countries it ships to, dispatch times and free-shipping thresholds as stated on its site.</li>
    <li><b>Catalog:</b> the compounds it lists, used to place it on the right peptide guides.</li>
  </ul>
  <h2>How we check it</h2>
  <p>We read the supplier's own website, its COA page and the reports themselves. When a lab offers public verification (Janoshik keys, lot lookups, QR records) we check that the report exists on the lab's side. When a supplier sends us documents by email, we only describe them as public if they are also published on the supplier's site.</p>
  <p>We do not buy and test products ourselves. A COA shows what was in one tested sample, not what is in every vial, so always match the batch number on your order to the report.</p>
  <p>See which suppliers use which lab on the <a href="/lab-tested-peptide-vendors.html">lab-tested vendors page</a>.</p>
  <h2>What leads to a warning or refusal</h2>
  <ul>
    <li>No lab named, or a lab we can't find any trace of: the card shows no third-party COA tag.</li>
    <li>Reports with no batch number or date, or the same report reused across products.</li>
    <li>Prescription products such as HGH, hCG or tadalafil: flagged with ⚠ on the card.</li>
    <li>SARMs: we don't list those suppliers and don't accept their money.</li>
  </ul>
  <h2>How often it's updated</h2>
  <p>A profile is updated when a supplier sends new information with a public link to it, when a reader reports a change, and when we recheck supplier sites. Each supplier profile shows the month of its last update.</p>
  <h2>Paid placements</h2>
  <p>Suppliers can pay for position (Featured). Paid cards are marked with ★. Some outbound links may be affiliate links; a commission never changes the order of suppliers or what a card says. A payment never changes the facts on a card: the lab, the COA status, the shipping data and any warning are the same for paying and non-paying suppliers. A paid supplier can update its promotion text and send corrections backed by a public source, like any other supplier.</p>
  <h2>Spot an error?</h2>
  <p>Tell us through the <a href="/contact.html">contact page</a> with a link to the source and we'll fix it.</p>"""
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "url": BASE + "/methodology.html",
           "name": "How We Check Supplier Data", "publisher": ORG}]
    return shell("methodology.html", "How We Check Peptide Supplier Data | ThePeptideRadar",
                 "What ThePeptideRadar records for each peptide supplier (third-party COAs, testing lab, batches, shipping), how it is checked, and what paid placements can't change.",
                 body, ld)


def main() -> None:
    n = len(parse_suppliers())
    for name, html in (("about.html", about(n)), ("contact.html", contact()), ("methodology.html", methodology())):
        (ROOT / name).write_text(html, encoding="utf-8")
    print(f"Rendered about, contact, methodology ({n} suppliers)")


if __name__ == "__main__":
    main()
