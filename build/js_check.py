"""Fail the build if any inline <script> in index.html or country pages has a JS syntax error.

Needs node; skipped with a warning when node is not installed.
"""
import shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not shutil.which("node"):
    print("node not found, JS syntax check skipped")
    sys.exit(0)
files = [ROOT / "index.html"] + sorted((ROOT / "suppliers").glob("*.html")) + sorted((ROOT / "vendors").glob("*.html")) + sorted((ROOT / "peptides").glob("*.html"))
js = r"""
const fs=require('fs');let bad=0;
for(const f of process.argv.slice(1)){const h=fs.readFileSync(f,'utf8');
const re=/<script(?![^>]*\bsrc=)(?![^>]*ld\+json)[^>]*>([\s\S]*?)<\/script>/g;let m;
while((m=re.exec(h))){try{new Function(m[1])}catch(e){console.log('JS ERROR in '+f+': '+e.message);bad=1}}}
process.exit(bad)"""
r = subprocess.run(["node", "-e", js] + [str(f) for f in files])
if r.returncode:
    sys.exit(1)
print(f"OK - inline JS parses in {len(files)} files")
