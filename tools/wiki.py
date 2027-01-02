#!/usr/bin/env python3
"""One wiki frame for every documentation page: the site's header, the wiki's sidebar on the left, the page on the right, one light/night choice.

    python3 tools/wiki.py            # frame every page listed below, and write the pages that hold slides or a text file
    python3 tools/wiki.py --check    # fail if a page would change (someone edited a list or synced without running this)

WIKIS below is the only list of pages. The product repos keep their own plain header; tools/sync_suite.py copies their pages here and runs this.
A page keeps its address and its own stylesheet; assets/wiki.css (cut from v4.css) and assets/wiki.js bring the frame and the colours.
"""
import html, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLIDES, TEXT = "slides", "text"

# (group, [(label, page, extra)]): page is relative to the product's folder. extra: {"under": [pages that light up this row]} or
# {"kind": SLIDES | TEXT, "of": the file shown on that page, "lead": one sentence}. A page starting with http leaves the site; one starting with / is another wiki.
WIKIS = {
    "omxcore": ("p-core", [
        ("Get started", [("Quick start", "wiki/index.html", {}), ("Full start guide", "start.html", {})]),
        ("Learn", [("Learn by playing", "learn.html", {}), ("How data is stored", "learn-columns.html", {}),
                   ("What happens to a query", "learn-query-engine.html", {}), ("Exact numbers", "learn-exact-numbers.html", {})]),
        ("How it works", [("What the engine does", "engine.html", {}), ("CPU or GPU: who decides", "auto-mode.html", {}),
                          ("Code made for your query", "gpu-jit.html", {}), ("Behind the scenes", "internals.html", {}),
                          ("How it got fast", "how-it-got-fast.html", {}), ("The story", "story.html", {})]),
        ("Speed", [("Benchmarks", "benchmarks.html", {"under": ["benchmarks-2026-10-14.html"]})]),
        ("Robot data", [("Overview", "robotics.html", {}), ("Quickstart", "robotics-quickstart.html", {}), ("Plugins", "robotics-plugins.html", {}),
                        ("Limits", "robotics-limits.html", {}), ("C API", "robotics-c-api.html", {})]),
        ("For agents", [("llms.txt", "wiki/agents.html", {"kind": TEXT, "of": "llms.txt", "lead": "What a coding agent reads to use omxcore. Give it this address:"})]),
    ]),
    "omxcode": ("p-code", [
        ("Get started", [("Quick start", "wiki/index.html", {}), ("Full start guide", "start.html", {})]),
        ("Learn", [("In slides", "wiki/slides.html", {"kind": SLIDES, "of": "learn/index.html", "lead": "omxcode from the first idea to the GPU. Use the arrow keys."})]),
        ("Concepts", [("How it works", "how.html", {}), ("Why omxcode", "why.html", {"under": ["why-details.html"]}), ("Agents and MCP", "agents.html", {}),
                      ("Models and AG-UI", "models.html", {})]),
        ("Explore", [("Components", "components.html", {}), ("Gallery", "gallery/index.html", {}), ("Tasks and benchmarks", "tasks.html", {})]),
        ("For agents", [("llms.txt", "wiki/agents.html", {"kind": TEXT, "of": "llms.txt", "lead": "What a coding agent reads to build an omxcode app. Give it this address:"})]),
    ]),
    "omxplorer": ("p-plorer", [
        ("Get started", [("Quick start", "wiki/index.html", {}), ("Try it in the browser", "https://app.omxlabs.tech", {})]),
        ("Slides", [("Two minutes", "wiki/slides.html", {"kind": SLIDES, "of": "deck.html", "lead": "What omxplore does, in two minutes. Use the arrow keys."}),
                    ("How it is built", "wiki/technical.html", {"kind": SLIDES, "of": "technical-deck.html", "lead": "The parts under the window. Use the arrow keys."})]),
        ("In the omxcore wiki", [("Robot data", "/omxcore/robotics.html", {}), ("C API", "/omxcore/robotics-c-api.html", {})]),
    ]),
}

def rel(page: str, target: str) -> str:
    """The link from one page to another; a folder's index.html is written as the folder."""
    r = os.path.relpath(target, os.path.dirname(page) or ".")
    if os.path.basename(r) == "index.html":
        r = (os.path.dirname(r) or ".") + "/"
    return r

def text_of(s: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()

def with_ids(doc: str) -> tuple[str, list[tuple[str, str]]]:
    """Every h2 that is plain HTML gets an id, and the list of them: the open page's sections in the sidebar."""
    out, seen = [], set(re.findall(r'\bid="([^"]+)"', doc))
    body_at, body_end = doc.index("<main"), doc.index("</main>")
    # a script or a comment may hold an h2 as text: not a section
    dead = [m.span() for m in re.finditer(r"<script.*?</script>|<!--.*?-->", doc, re.S)]
    def one(m):
        if not body_at < m.start() < body_end or any(a <= m.start() < b for a, b in dead):
            return m.group(0)
        attrs, label = m.group(1), text_of(m.group(2))
        got = re.search(r'\bid="([^"]+)"', attrs)
        if got:
            i = got.group(1)
        else:
            base = "s-" + (re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")[:48] or "part")
            i, n = base, 2
            while i in seen:
                i, n = f"{base}-{n}", n + 1
            seen.add(i)
            attrs += f' id="{i}"'
        if label:
            out.append((i, label))
        return f"<h2{attrs}>{m.group(2)}</h2>"
    return re.sub(r"<h2([^>]*)>(.*?)</h2>", one, doc, flags=re.S), out

def nav(product: str, page: str, sections) -> str:
    groups, rows = WIKIS[product][1], []
    for title, items in groups:
        rows.append(f"      <p>{title}</p>")
        for label, target, extra in items:
            if target.startswith("http"):
                rows.append(f'      <a href="{target}" target="_blank" rel="noopener">{label} <em aria-label="opens another site">↗</em></a>')
                continue
            other = target.startswith("/")
            path = target[1:] if other else f"{product}/{target}"
            here = path == page or page in [f"{product}/{u}" for u in extra.get("under", [])]
            on = ' class="on" aria-current="page"' if here else ""
            rows.append(f'      <a{on} href="{rel(page, path)}">{label}</a>')
            if here and len(sections) > 1:
                rows.append('      <div class="wiki-sections">' + "".join(f'<a href="#{i}">{html.escape(t, quote=False)}</a>' for i, t in sections) + "</div>")
    return ("<!-- wiki:nav (tools/wiki.py) -->\n"
            f'    <details class="wiki-toc"><summary>{name(product)} wiki pages</summary><nav class="wiki-nav" aria-label="{name(product)} wiki">\n'
            f'      <a class="up" href="{rel(page, product + "/index.html")}">{name(product)}</a>\n' + "\n".join(rows) + "\n    </nav></details>\n    <!-- /wiki:nav -->")

def name(product: str) -> str:
    """What a reader sees. The app is called omxplore; its folder, addresses and key stay omxplorer."""
    return {"omxplorer": "omxplore"}.get(product, product)

def head_links(page: str) -> str:
    r = os.path.relpath("assets", os.path.dirname(page))
    return (f'<!-- wiki:head --><link rel="stylesheet" href="{r}/omxqua/src/fonts.css"><link rel="stylesheet" href="{r}/wiki.css">'
            f'<script src="{r}/wiki.js"></script><script src="{r}/v4.js" defer></script><!-- /wiki:head -->\n')

OPEN = ('<!-- wiki:open --><a class="skip" href="#{main}">Skip to content</a>\n<header class="site"></header>\n<div class="wiki-shell wiki-wide">\n    '
        '{nav}\n<div class="wiki-detail"><!-- /wiki:open -->\n')
CLOSE = "<!-- wiki:close --></div></div>\n<footer data-v4-footer></footer><!-- /wiki:close -->\n"

def root_tag(doc: str, page: str, product: str) -> str:
    """<html>: which product's colour, where the site's root is, and no fixed theme (assets/wiki.js sets the reader's)."""
    m = re.search(r"<html([^>]*)>", doc)
    attrs = re.sub(r'\s*data-(theme|root|wiki|cta-label|cta-href)="[^"]*"', "", m.group(1))
    cls = re.search(r'class="([^"]*)"', attrs)
    names = [c for c in (cls.group(1).split() if cls else []) if c not in ("p-core", "p-code", "p-plorer")] + [WIKIS[product][0]]
    attrs = re.sub(r'\s*class="[^"]*"', "", attrs) + f' class="{" ".join(names)}"'
    root = os.path.relpath(".", os.path.dirname(page))
    attrs += f' data-root="{root}" data-wiki="{product}" data-cta-label="{name(product)} overview" data-cta-href="{rel(page, product + "/index.html")}"'
    return doc[:m.start()] + f"<html{attrs}>" + doc[m.end():]

def frame(doc: str, page: str, product: str) -> str:
    for need in (r"<html[^>]*>", r'<main[^>]*\bid="[^"]+"', "</main>", "</head>"):
        if not re.search(need, doc):
            raise SystemExit(f"{page}: no {need} in it, so it can't be framed")
    doc = re.sub(r'<nav class="rnav".*?</nav>\s*', "", doc, flags=re.S)       # the robotics pages' own row of links: the sidebar has them
    doc, sections = with_ids(doc)
    bar = nav(product, page, sections)
    main = re.search(r'<main[^>]*\bid="([^"]+)"', doc).group(1)
    top = OPEN.replace("{main}", main).replace("{nav}", bar)
    if "<!-- wiki:nav" in doc:                                     # framed before: the list may have changed
        if "<!-- wiki:head -->" not in doc:                        # a quick start: written here by hand around its list
            return re.sub(r"<!-- wiki:nav.*?<!-- /wiki:nav -->", lambda _: bar, doc, count=1, flags=re.S)
        for mark, new in (("head", head_links(page)), ("open", top), ("close", CLOSE)):
            doc, n = re.subn(rf"<!-- wiki:{mark} -->.*?<!-- /wiki:{mark} -->\n", lambda _: new, doc, count=1, flags=re.S)
            if n != 1:
                raise SystemExit(f"{page}: its wiki:{mark} marks are damaged, sync it again")
        return root_tag(doc, page, product)
    if "<!-- shell:head" in doc:                                   # omxcore's pages: scripts/site_shell.py wrote their header and footer
        shell = re.search(r'<div class="screen">\s*<!-- shell:head.*?<!-- /shell:head -->', doc, re.S)
        keep = "".join(re.findall(r"<noscript>.*?</noscript>", shell.group(0), re.S))
        doc = doc[:shell.start()] + top + '<div class="screen">\n' + keep + doc[shell.end():]
        foot = re.search(r"<!-- shell:foot.*?<!-- /shell:foot -->\s*</div>", doc, re.S)
        if not foot:
            raise SystemExit(f"{page}: no shell:foot after its shell:head")
        doc = doc[:foot.start()] + "</div>\n" + CLOSE + doc[foot.end():]
    else:                                                          # omxcode's: a header, perhaps a row of links, the page, a footer
        start = re.search(r"<body[^>]*>", doc).end()
        first = re.search(r"<main", doc).start()
        lost = re.sub(r'<a class="(?:p?skip)".*?</a>|<header.*?</header>|<nav class="ppages".*?</nav>|<!--.*?-->', "", doc[start:first], flags=re.S).strip()
        if lost:
            raise SystemExit(f"{page}: something other than the page's header stands before <main>, look at it: {lost[:200]}")
        foot = re.search(r"<footer.*?</footer>", doc, re.S)
        if not foot:
            raise SystemExit(f"{page}: no <footer> to replace")
        doc = doc[:foot.start()] + CLOSE + doc[foot.end():]
        doc = doc[:start] + "\n" + top + doc[first:]
    doc = doc.replace("</head>", head_links(page) + "</head>", 1)
    return root_tag(doc, page, product)

def holder(product: str, page: str, label: str, x: dict) -> str:
    """A wiki page made here: slides in a frame, or a text file."""
    of = f"{product}/{x['of']}"
    link, root = rel(page, of), os.path.relpath(".", os.path.dirname(page))
    if x["kind"] == SLIDES:
        title = {"omxcode": "Learn it in slides"}.get(product, f"omxplore: {label.lower()}")
        body = (f'<p>{x["lead"]}</p>\n<div class="wiki-slides"><iframe src="{link}" title="{html.escape(title)}" loading="lazy" allow="fullscreen"></iframe></div>\n'
                f'<p><a class="btn" href="{link}">Open full screen</a></p>')
    else:
        title = "For agents"
        address = f"https://omxlabs.tech/{of}"
        body = (f'<p>{x["lead"]}</p>\n<div class="install-bar"><code>{address}</code><button type="button" data-copy="{address}">Copy</button></div>\n'
                f'<pre class="wiki-text"><code>{html.escape((ROOT / of).read_text(), quote=False)}</code></pre>')
    icon = {"omxcore": "core", "omxcode": "code", "omxplorer": "plorer"}[product]
    return f"""<!doctype html>
<html lang="en" class="{WIKIS[product][0]}" data-root="{root}" data-wiki="{product}" data-cta-label="{name(product)} overview" data-cta-href="{rel(page, product + '/index.html')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {name(product)} wiki</title>
<meta name="description" content="{html.escape(x['lead'])}">
<link rel="canonical" href="https://omxlabs.tech/{page}">
<link rel="icon" href="{root}/assets/favicon-{icon}.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}/assets/omxqua/src/fonts.css">
<link rel="stylesheet" href="{root}/assets/v4.css">
<script src="{root}/assets/wiki.js"></script>
<script src="{root}/assets/v4.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"></header>
<div class="wiki-shell wiki-wide">
    {nav(product, page, [])}
<main id="main" class="wiki-detail wiki-article wiki-full">
<p class="eyebrow">{name(product)} wiki</p>
<h1>{title}</h1>
{body}
</main></div>
<footer data-v4-footer></footer>
</body>
</html>
"""

def main():
    check, changed = "--check" in sys.argv, []
    def put(path: Path, new: str):
        if not path.exists() or path.read_text() != new:
            changed.append(str(path.relative_to(ROOT)))
            if not check:
                path.write_text(new)
    # the frame's own rules are cut from v4.css, so a wiki page and the rest of the site can't drift apart
    parts = re.findall(r"/\* frame \*/(.*?)/\* end frame \*/", (ROOT / "assets/v4.css").read_text(), re.S)
    own = (ROOT / "assets/wiki-skin.css").read_text()
    put(ROOT / "assets/wiki.css", "/* Written by tools/wiki.py from v4.css (the parts between frame marks) and wiki-skin.css: edit those. */\n" + "".join(parts) + own)
    for product, (_, groups) in WIKIS.items():
        for _, items in groups:
            for label, target, extra in items:
                if target.startswith(("http", "/")):
                    continue
                if "kind" in extra:
                    page = f"{product}/{target}"
                    put(ROOT / page, holder(product, page, label, extra))
                    continue
                for t in [target, *extra.get("under", [])]:
                    page = f"{product}/{t}"
                    if not (ROOT / page).exists():
                        raise SystemExit(f"{page} is in the {product} wiki's list but not on the site")
                    put(ROOT / page, frame((ROOT / page).read_text(), page, product))
    print(("would change: " if check else "wrote: ") + (", ".join(changed) or "nothing"))
    if check and changed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
