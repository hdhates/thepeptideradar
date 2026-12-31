# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Behavior

- Never ask for confirmation before making changes. Just do it.
- Never end responses with questions like "Want me to do X?" or "Should I also fix Y?" — just do it or say what was done.
- Edit, commit, and push without pausing to confirm.

## Business goal and standing rules (from Hugo)

- Goal: 40 paying suppliers. One paid plan only: Featured $99/mo (Guide Sponsor and Spotlight dropped 2026-12-21 to keep it simple; no spot limits). Payment goes to the business PayPal peptideradar@gmail.com (approved 2026-12-18) via _xclick links on advertise.html with the amount prefilled. Do not use Hugo's personal paypal.me anymore.
- Never send or reply to emails without Hugo's explicit go-ahead. Check the thread first and never double-message.
- Outreach cadence (Hugo, 2026-12-21): one email, at most one follow-up after 7 days, then drop it. Never write the same supplier repeatedly.
- Do not add a supplier to the site until they have replied or applied themselves.
- Emails: human tone, no em dashes. No mailing address in emails: Hugo declined (2026-12-20), his call on the CASL risk. Do not ask again.
- Do not list or take money from vendors selling SARMs; flag prescription products (HGH, hCG, tadalafil) with a ⚠ note.
- Collected vendor prices live in data/prices.json and feed /peptide-prices.html (build/render_prices_page.py).
- Affiliate programs: accept when a supplier offers one (decided 2026-12-21). Disclosed on disclaimer/about/methodology; a commission never changes ranking, order or card data. Hugo says he is 21 (2026-12-21), so 21+ programs are OK; he ticks any age gate himself, Claude/Chrome never do, and never tick an "I am a researcher" gate for him. Helion Research: referral code requested 2026-12-21 (20% lifetime). Liberty, PeptYes, NextGenPeps: can be reopened. Status: Ascend Research joined 2026-12-21 (GoAffPro, 10%, link https://www.ascendaus.com/?ref=peptideradargmailcom, code PEPTIDERADARGMA, dashboard ascendpeptides.goaffpro.com); Costides skipped (researcher gate). Open programs for Hugo to sign up himself (2026-12-23): Liberty libertypeptides.com/affiliate-program/ (Colin links it to code RADAR, 21% off, once live), Alpha Peptides affiliates.alpha-peptides.com/create-account, Molecular Solutions mspeptides.com/affiliate-registration/ (20% first order / 10% repeat, no PayPal payout). Added 2026-12-26: Biolinx biolinxlabs.idevaffiliate.com/register (25% all orders, lifetime), PSPeptides pspeptides.com/affiliate-registration/?ref=affiliateak (18%), Visovera visovera.com/affiliate-registration/ (15% then 12%), Peeps & Peps peepsandpeps.com/affiliate-program/, Snowman snowmanresearch.com/snowball-rewards (10% lifetime, code PEPTIDERADAR10), NextGenPeps nextgenpeps.com/affiliate. Liberty: accepted 2026-12-31, referral link in its affiliate portal (Hugo to send it). Helion LIVE 2026-12-29: link https://helionresearchusa.com/?ref=peptideradar, code PEPTIDERADAR, 20% rising to 25/30%. More offers 2026-12-26/31: PSPeptides 20% + 15% reader code after applying, Vanta 20% partners.thevantareserve.com/create-account, Purecode 20%, Honest Peptide 10% (WP Affiliate), EverVial 20% evervial.com/sell?code=PEPTIDERADAR, American Vials 10%, Peeps & Peps 30% first order. Purilab (testing lab, not a supplier): partner application at purilab.org/partners, credits to test listed suppliers' vials.
- Pending: run the build on or after 2027-01-01 so titles say 2027 (YEAR = today's year). Holdbacks waiting on replies: Peptency (country?), Global Peptide Sciences (public COAs?), qntmbio.com (COAs, name clash with Quantum Peptides CA), Leoma Labs (country, no public COAs). Molecule Dept (ex-PURE Labs, removed for Cardarine) asked to be relisted: only after Chrome confirms no SARMs on moleculedept.com. Mark affiliate links as such on the card when added.
- No free periods or discounts: no free months, no 'two months free' yearly plan. Featured only for suppliers who have paid.

## Money first (Hugo, 2026-12-31)

- Hugo's main goal is revenue. Every change should make Featured more valuable and make suppliers want to pay. Paying suppliers get every legitimate advantage: first everywhere, alternatives on competitor pages, no competitors on their own page, gold sticky CTA, monthly click report.
- Limits that stay (they protect the business and its Flippa value): a payment never changes COA or test data, Featured keeps its ★ badge, disclosure stays on disclaimer/methodology.
- Replies to new free listings may end with one short, honest line about Featured ($99/mo) instead of no mention. Mid-January: pitch Featured to listed suppliers using real click numbers.

## Growth strategy (decided 2026-12-20, superseded on pitching by the section above)

- Priority is growth, not sales: more suppliers listed (target 150-200), more traffic, more backlinks. Revenue follows traffic.
- No cold paid pitches for now. Do not end replies with a Featured/price upsell. The advertise page stays up for inbound interest; existing paying suppliers (Axis, NovaForge, WTW) get normal renewals.
- Outreach = give, don't ask: free listing + free "Listed on ThePeptideRadar" badge (backlink). Every listed supplier's profile page shows its badge code.
- Return to paid pitches once Search Console shows real numbers worth quoting (e.g. hundreds of clicks per month), using those numbers.

- Ads: Hugo decided NO ads on the site (2026-12-31). Do not propose ad networks or sold banners again; money comes from Featured and affiliate links.
