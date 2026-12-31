"""Run every build step.

Usage: python build/run_all.py
"""
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
STEPS = [
    ("Render country pages", "render_countries.py"),
    ("Render vendor profile pages", "render_vendors.py"),
    ("Render about/contact/methodology", "render_static_pages.py"),
    ("Render lab-tested vendors page", "render_lab_page.py"),
    ("Render price comparison page", "render_prices_page.py"),
    ("Inject Featured blocks into guides", "inject_featured.py"),
    ("Inject directory lists into guides", "inject_directory_lists.py"),
    ("Regenerate sitemap", "gen_sitemap.py"),
    ("Run SEO linter", "seo_check.py"),
    ("Check inline JS syntax", "js_check.py"),
]
# OG image regen is opt-in; only run when --og passed
if "--og" in sys.argv:
    STEPS.insert(0, ("Regenerate OG image", "make_og.py"))

for label, script in STEPS:
    print(f"\n=== {label} ===")
    r = subprocess.run([sys.executable, str(BUILD / script)])
    if r.returncode != 0:
        print(f"FAILED: {script}")
        sys.exit(r.returncode)

print("\nAll steps passed.")
