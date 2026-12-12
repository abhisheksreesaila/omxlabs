#!/usr/bin/env python3
"""Sync omxcore, omxcode, and omxqua public sites into omxlabs.tech subfolders.

Run from anywhere:
    python3 /home/abhisheksreesaila/Projects/omxlabs/tools/sync_suite.py
"""
import re, shutil, subprocess
from pathlib import Path

OMXLABS = Path(__file__).resolve().parent.parent
OMXCODE = Path("/home/abhisheksreesaila/Projects/mxapp/mojo-ui-omxcode/docs")
MXFRAME_SITE = Path("/home/abhisheksreesaila/Projects/mxframe/docs/site")
MXFRAME_BENCH = Path("/home/abhisheksreesaila/Projects/mxframe/docs/bench")
OMXQUA = Path("/home/abhisheksreesaila/Projects/omxqua")

# Pages made here in omxlabs, not in the product repos: a wipe must keep them (the slides were one sync from
# being deleted, 2026-11-29). check_nothing_lost() below catches any page added later and not listed here.
SITE_OWNED = {"omxqua": ["deck.html"], "omxcode": ["deck.html"]}

def clean_dir(d: Path):
    # Only ever wipe a folder inside omxlabs: run outside this file (exec, stdin), __file__ once pointed at ~/Projects
    # and this deleted the omxqua repo itself (2026-11-28).
    if OMXLABS not in d.resolve().parents or not (OMXLABS / "CNAME").exists():
        raise SystemExit(f"refusing to clean {d}: not inside the omxlabs site")
    kept = {fn: (d / fn).read_bytes() for fn in SITE_OWNED.get(d.name, []) if (d / fn).is_file()}
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    for fn, data in kept.items():
        (d / fn).parent.mkdir(parents=True, exist_ok=True)
        (d / fn).write_bytes(data)

def check_nothing_lost():
    # Any tracked file the sync removed is a page or asset the live site would lose: stop before it gets committed.
    gone = subprocess.run(["git", "ls-files", "--deleted", "omxcore", "omxcode", "omxqua"],
                          cwd=OMXLABS, capture_output=True, text=True).stdout.split()
    if gone:
        raise SystemExit("sync removed tracked files the source repos don't have:\n  " + "\n  ".join(gone)
                         + "\nAdd them to SITE_OWNED, or `git rm` them on purpose, then sync again.")

def dir_mb(d: Path) -> float:
    return sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) / (1024 * 1024)

# 1. Sync omxcore (mxframe/docs/site + mxframe/docs/bench)
dst_core = OMXLABS / "omxcore"
clean_dir(dst_core)
for item in MXFRAME_SITE.iterdir():
    if item.name == "bench" and item.is_symlink():
        continue
    target = dst_core / item.name
    if item.is_dir():
        shutil.copytree(item, target)
    else:
        shutil.copy2(item, target)
shutil.copytree(MXFRAME_BENCH, dst_core / "bench")
print(f"Synced omxcore/ ({dir_mb(dst_core):.2f} MB)")

# 2. Sync omxqua (omxqua/docs public pages + omxqua/src + omxqua/fonts)
dst_qua = OMXLABS / "omxqua"
clean_dir(dst_qua)
shutil.copytree(OMXQUA / "src", dst_qua / "src")
shutil.copytree(OMXQUA / "fonts", dst_qua / "fonts")
for fn in ["site.css", "favicon-qua.svg", "index.html", "craft.html", "research.html", "showcase.html"]:
    src_f = OMXQUA / "docs" / fn
    if not src_f.exists():
        continue
    if fn.endswith(".html"):
        txt = src_f.read_text()
        txt = txt.replace("../src/", "src/").replace("../fonts/", "fonts/")
        # Make suite bar links root-relative when served on omxlabs.tech
        txt = (txt
            .replace('href="https://omxlabs.tech/"', 'href="/"')
            .replace('href="https://omxlabs.tech/omxcore/"', 'href="/omxcore/"')
            .replace('href="https://omxlabs.tech/omxcode/"', 'href="/omxcode/"')
            .replace('href="https://omxlabs.tech/omxqua/"', 'href="/omxqua/"')
            .replace('href="https://omxlabs.tech/omxcode/gallery/"', 'href="/omxcode/gallery/"'))
        (dst_qua / fn).write_text(txt)
    else:
        shutil.copy2(src_f, dst_qua / fn)
print(f"Synced omxqua/  ({dir_mb(dst_qua):.2f} MB)")

# 3. Sync omxcode (public HTML/CSS/JS + gallery + learn + omxqua + referenced img/launch assets)
dst_code = OMXLABS / "omxcode"
clean_dir(dst_code)

public_top_files = [
    "index.html", "agents.html", "components.html", "how.html", "models.html",
    "omxconsole.html", "omxome.html", "omxplorer.html", "start.html", "tasks.html",
    "why.html", "why-details.html", "site.css", "site.js", "projects.css", "projects.js", "llms.txt",
]
for fn in public_top_files:
    f = OMXCODE / fn
    if f.exists():
        shutil.copy2(f, dst_code / fn)

for sub in ["gallery", "omxqua", "learn"]:
    if (OMXCODE / sub).exists():
        shutil.copytree(OMXCODE / sub, dst_code / sub)

# Parse all referenced relative assets from all copied HTML/CSS/JS files so we copy only used img/ & launch/ files
pat = re.compile(r'''(?:src|href|poster|data-src)\s*=\s*["']([^"'#?]+)''')
url_pat = re.compile(r'''url\(["']?([^"')#?]+)''')
js_pat = re.compile(r'''["']((?:\.\./)?(?:img|launch)/[^"'#?]+)["']''')

scan_files = list(dst_code.rglob("*.html")) + list(dst_code.rglob("*.css")) + list(dst_code.rglob("*.js"))
copied_refs = set()
for f in scan_files:
    txt = f.read_text(errors="ignore")
    rel_parent = f.parent.relative_to(dst_code)
    for m in list(pat.finditer(txt)) + list(url_pat.finditer(txt)) + list(js_pat.finditer(txt)):
        val = m.group(1)
        if val.startswith(("http://", "https://", "mailto:", "data:", "//", "javascript:", "/")):
            continue
        src_resolved = (OMXCODE / rel_parent / val).resolve()
        try:
            rel_to_docs = src_resolved.relative_to(OMXCODE.resolve())
        except ValueError:
            continue
        if src_resolved.is_file() and str(rel_to_docs) not in copied_refs:
            out_f = dst_code / rel_to_docs
            out_f.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_resolved, out_f)
            copied_refs.add(str(rel_to_docs))

# Also make omxcode's cross-suite links to omxlabs.tech/ root-relative in the synced copy
for html in list(dst_code.rglob("*.html")):
    txt = html.read_text(errors="ignore")
    new = (txt
        .replace('href="https://omxlabs.tech/"', 'href="/"')
        .replace('href="https://omxlabs.tech/omxcore/"', 'href="/omxcore/"')
        .replace('href="https://omxlabs.tech/omxcode/"', 'href="/omxcode/"')
        .replace('href="https://omxlabs.tech/omxqua/"', 'href="/omxqua/"')
        .replace('href="https://omxlabs.tech/omxcode/gallery/"', 'href="/omxcode/gallery/"'))
    if new != txt:
        html.write_text(new)

print(f"Synced omxcode/ ({dir_mb(dst_code):.2f} MB, {len(copied_refs)} referenced asset files)")

check_nothing_lost()
print("Nothing tracked was lost.")
