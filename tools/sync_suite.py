#!/usr/bin/env python3
"""Sync omxcore, omxcode, and omxqua public sites into omxlabs.tech subfolders.

Run from anywhere:
    python3 /home/abhisheksreesaila/Projects/omxlabs/tools/sync_suite.py            # all three
    python3 /home/abhisheksreesaila/Projects/omxlabs/tools/sync_suite.py omxcore    # only the ones named

The copied pages then get the wiki's header and sidebar (tools/wiki.py).

To try it on a branch, run a copy of this site and point OMXCODE_DOCS, MXFRAME_DOCS or OMXQUA_DIR at the worktree.
"""
import os, re, shutil, subprocess, sys
from pathlib import Path

OMXLABS = Path(__file__).resolve().parent.parent
PROJECTS = Path("/home/abhisheksreesaila/Projects")
OMXCODE = Path(os.environ.get("OMXCODE_DOCS", PROJECTS / "mxapp/mojo-ui-omxcode/docs"))
MXFRAME = Path(os.environ.get("MXFRAME_DOCS", PROJECTS / "mxframe/docs"))
MXFRAME_SITE, MXFRAME_BENCH = MXFRAME / "site", MXFRAME / "bench"
OMXQUA = Path(os.environ.get("OMXQUA_DIR", PROJECTS / "omxqua"))

# Pages made here in omxlabs, not in the product repos: a wipe must keep them (the slides were one sync from
# being deleted, 2026-11-29). check_nothing_lost() below catches any page added later and not listed here.
SITE_OWNED = {
    "omxqua": ["deck.html"],
    "omxcore": ["index.html", "wiki/index.html", "wiki/agents.html"],
    "omxcode": [
        "deck.html", "index.html", "wiki/index.html", "wiki/agents.html", "wiki/slides.html",
        # on no page since the paper redesign (2026-12-22); kept so links people already have still work
        "img/android-gallery.png", "img/clip-claims.jpg", "img/clip-claims.mp4", "img/clip-drone.jpg", "img/clip-drone.mp4",
        "img/clip-warehouse.jpg", "img/clip-warehouse.mp4", "img/console-https.jpg",
        "img/console-jupyter.jpg", "img/omx/clip-live.mp4", "img/omx/clip-map.mp4",
        "img/omx/clip-pin.jpg", "img/omx/clip-pin.mp4", "img/omx/mac-heatpump.jpg", "img/clip-robots.jpg", "img/clip-robots.mp4",
        "img/omx/phone-dark.jpg", "img/omx/phone-home.jpg",
        "launch/iso/one-app.html", "launch/iso/smooth-tap.html",
    ],
}

ONLY = sys.argv[1:]
NEEDS = {"omxcore": [MXFRAME_SITE / "index.html", MXFRAME_BENCH, MXFRAME.parent / "visualize"],
         "omxqua": [OMXQUA / "src", OMXQUA / "fonts", OMXQUA / "docs"], "omxcode": [OMXCODE / "index.html", OMXCODE / "site.css"]}

def check_first():
    # Before anything is wiped: the names are known, the sources are there, and they have every page the wikis list.
    if wrong := set(ONLY) - set(NEEDS):
        raise SystemExit(f"no such product: {', '.join(sorted(wrong))} (one of {', '.join(NEEDS)})")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(OMXLABS / "tools"))
    from wiki import WIKIS
    src = {"omxcore": MXFRAME_SITE, "omxcode": OMXCODE}
    for name in ONLY or NEEDS:
        want = list(NEEDS[name])
        if name in src:
            pages = [p for _, items in WIKIS[name][1] for _, t, x in items if "kind" not in x and not t.startswith(("http", "/")) for p in [t, *x.get("under", [])]]
            want += [src[name] / p for p in pages if p not in SITE_OWNED.get(name, [])]
        if missing := [str(p) for p in want if not p.exists()]:
            raise SystemExit(f"{name}: not in the source, nothing was changed:\n  " + "\n  ".join(missing))
KEPT = {}

def put_back(d: Path):
    # The product repos have an index.html too: this site's own pages win.
    for fn, data in KEPT.pop(d.name, {}).items():
        (d / fn).parent.mkdir(parents=True, exist_ok=True)
        (d / fn).write_bytes(data)

def clean_dir(d: Path):
    # Only ever wipe a folder inside omxlabs: run outside this file (exec, stdin), __file__ once pointed at ~/Projects
    # and this deleted the omxqua repo itself (2026-11-28).
    if OMXLABS not in d.resolve().parents or not (OMXLABS / "CNAME").exists():
        raise SystemExit(f"refusing to clean {d}: not inside the omxlabs site")
    kept = {fn: (d / fn).read_bytes() for fn in SITE_OWNED.get(d.name, []) if (d / fn).is_file()}
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    KEPT[d.name] = kept

def check_nothing_lost():
    # Any tracked file the sync removed is a page or asset the live site would lose: stop before it gets committed.
    gone = subprocess.run(["git", "ls-files", "--deleted", "omxcore", "omxcode", "omxqua"],
                          cwd=OMXLABS, capture_output=True, text=True).stdout.split()
    if gone:
        raise SystemExit("sync removed tracked files the source repos don't have:\n  " + "\n  ".join(gone)
                         + "\nAdd them to SITE_OWNED, or `git rm` them on purpose, then sync again.")

def local_links(html: str) -> str:
    # Links between the suite's pages become root-relative. Only <a> tags: a canonical link must keep the full address.
    return re.sub(r'(<a\b[^>]*?\bhref=")https://omxlabs\.tech(/(?:omxplorer/|omxcore/|omxcode/|omxqua/|omxcode/gallery/)?")', r"\1\2", html)

def raw_runs(folder: str, names: list[str]) -> set[str]:
    # The full robotics and serving runs (3.6 MB) are on no page; the quick ones have always been here.
    if Path(folder).name == "robotics":
        return {n for n in names if "-quick." not in n and n != "README.md"}
    return {"serving"} & set(names)

def dir_mb(d: Path) -> float:
    return sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) / (1024 * 1024)

check_first()
import atexit
atexit.register(lambda: [put_back(OMXLABS / name) for name in list(KEPT)])   # also when a copy fails half way

# 1. Sync omxcore (mxframe/docs/site + mxframe/docs/bench)
if not ONLY or "omxcore" in ONLY:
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
    shutil.copytree(MXFRAME_BENCH, dst_core / "bench", ignore=raw_runs)
    shutil.copytree(MXFRAME_BENCH.parent.parent / "visualize", dst_core / "visualize")   # the footer's "Kernel visualizer"
    put_back(dst_core)
    print(f"Synced omxcore/ ({dir_mb(dst_core):.2f} MB)")

# 2. Sync omxqua (omxqua/docs public pages + omxqua/src + omxqua/fonts)
if not ONLY or "omxqua" in ONLY:
    dst_qua = OMXLABS / "omxqua"
    clean_dir(dst_qua)
    shutil.copytree(OMXQUA / "src", dst_qua / "src")
    shutil.copytree(OMXQUA / "fonts", dst_qua / "fonts")
    for fn in ["site.css", "favicon-qua.svg", "index.html", "craft.html", "research.html", "showcase.html"]:
        src_f = OMXQUA / "docs" / fn
        if not src_f.exists():
            continue
        if fn.endswith((".html", ".css")):
            txt = src_f.read_text()
            txt = txt.replace("../src/", "src/").replace("../fonts/", "fonts/")
            # Make suite bar links root-relative when served on omxlabs.tech
            txt = local_links(txt)
            (dst_qua / fn).write_text(txt)
        else:
            shutil.copy2(src_f, dst_qua / fn)
    put_back(dst_qua)
    print(f"Synced omxqua/  ({dir_mb(dst_qua):.2f} MB)")

# 3. Sync omxcode (public HTML/CSS/JS + gallery + learn + omxqua + referenced img/launch assets)
if not ONLY or "omxcode" in ONLY:
    dst_code = OMXLABS / "omxcode"
    clean_dir(dst_code)

    public_top_files = [
        "index.html", "agents.html", "components.html", "how.html", "models.html",
        "omxconsole.html", "omxome.html", "omxplorer.html", "start.html", "tasks.html",
        "why.html", "why-details.html", "site.css", "site.js", "paper.css", "paper-dark.css", "paper-skin.css", "cover.js", "console.js", "tour.js", "projects.css", "projects.js", "llms.txt",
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
        new = local_links(txt)
        if new != txt:
            html.write_text(new)

    put_back(dst_code)
    print(f"Synced omxcode/ ({dir_mb(dst_code):.2f} MB, {len(copied_refs)} referenced asset files)")

check_nothing_lost()
print("Nothing tracked was lost.")
subprocess.run([sys.executable, str(OMXLABS / "tools/wiki.py")], check=True)
