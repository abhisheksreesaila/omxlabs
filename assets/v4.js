/* omxlabs.tech v4 shared navigation, footer, interactions, and TPC-H chart */
(() => {
  const html = document.documentElement;
  const root = html.dataset.root || ".";
  const ctaLabel = html.dataset.ctaLabel || "Explore omxcore";
  const ctaHref = html.dataset.ctaHref || `${root}/omxcore/`;
  const homeUrl = root === "." ? "./" : `${root}/`;

  // Restore saved light/dark preference before user interaction
  let savedTheme = "";
  try { savedTheme = localStorage.getItem("omxV4Theme") || ""; } catch {}
  if (savedTheme === "dark" || savedTheme === "light") html.dataset.theme = savedTheme;

  const menus = [
    ["Stack", [
      ["omxcore", "GPU-native SQL & DataFrame engine", "var(--core-dot)", `${root}/omxcore/`],
      ["omxcode", "GPU-native app framework for people & agents", "var(--code-dot)", `${root}/omxcode/`],
      ["omxqua", "Design language: surfaces, motion, type", "var(--qua-dot)", `${root}/omxqua/`]
    ]],
    ["Apps", [
      ["omxplorer", "Robotics workbench · video, sensors, fleet SQL", "var(--plorer-dot)", `${root}/omxplorer/`, "flagship"],
      ["omxconsole", "Download, run and share MAX models", "var(--console-dot)", `${root}/omxconsole/`],
      ["omxplay", "Local browser agent with an airlock", "var(--play-dot)", `${root}/omxplay/`],
      ["omxome", "Shared-tablet home assistant", "var(--ome-dot)", `${root}/omxome/`],
      ["omxfilm", "Videos written as plain text", "var(--film-dot)", `${root}/omxfilm/`]
    ]],
    ["Research", [
      ["01 · Data", "Where should data move? (omxcore)", "var(--core-dot)", `${root}/research/#r-data`],
      ["02 · Intelligence", "Models that adapt to one person (omxpert)", "var(--qua-dot)", `${root}/research/#r-intel`],
      ["03 · Interaction", "People and agents sharing controls", "var(--code-dot)", `${root}/research/#r-inter`],
      ["Research log", "Dated wins, losses, and benchmarks", "#8a8f87", `${root}/research/#research-log`]
    ]],
    ["Docs", [
      ["omxcore wiki", "Quick start, Colab, Python / SQL / C API", "var(--core-dot)", `${root}/omxcore/wiki/`],
      ["omxcode wiki", "Build an app, MCP tools, platforms", "var(--code-dot)", `${root}/omxcode/wiki/`],
      ["omxplorer wiki", "Download, ROS 2 bags, fleet SQL", "var(--plorer-dot)", `${root}/omxplorer/wiki/`],
      ["llms.txt", "Machine-readable docs for coding agents", "#8a8f87", `${root}/llms.txt`]
    ]]
  ];

  const flask = '<svg class="flask" viewBox="0 0 24 24" aria-hidden="true"><path class="liq" d="M7.9 14H16.1L19.28 20.55A1 1 0 0 1 18.38 22H5.62A1 1 0 0 1 4.72 20.55Z"/><circle cx="12" cy="6" r="1.1"/><circle cx="12" cy="6" r="1.1"/><circle cx="12" cy="6" r="1.1"/><circle cx="12" cy="6" r="1.1"/><circle cx="12" cy="6" r="1.1"/><path class="glass" d="M10 2v7.527a2 2 0 0 1-.211.896L4.72 20.55a1 1 0 0 0 .9 1.45h12.76a1 1 0 0 0 .9-1.45l-5.069-10.127A2 2 0 0 1 14 9.527V2M8.5 2h7M7 16h10"/></svg>';

  const header = document.querySelector("header.site");
  if (header) {
    header.innerHTML =
      `<div class="in">` +
      `<a class="brand" href="${homeUrl}">${flask}omxlabs</a>` +
      menus.map(([name, items]) =>
        `<details class="menu"><summary>${name}</summary><div class="drop">` +
        items.map(([n, d, c, h, f]) =>
          `<a href="${h}" style="--c:${c}"><i></i><b>${n}${f ? `<span class="flag">${f}</span>` : ""}</b><small>${d}</small></a>`
        ).join("") +
        `</div></details>`
      ).join("") +
      `<div class="nav-right">` +
      `<a class="plain" href="https://github.com/abhisheksreesaila">GitHub</a>` +
      `<button type="button" class="theme-btn" id="theme-toggle"></button>` +
      `<a class="cta" href="${ctaHref}">${ctaLabel}</a>` +
      `</div></div>`;
  }

  const foot = document.querySelector("footer[data-v4-footer]");
  if (foot) {
    foot.innerHTML = `<div class="wrap">
      <div><b>Stack</b><a href="${root}/omxcore/">omxcore</a><a href="${root}/omxcode/">omxcode</a><a href="${root}/omxqua/">omxqua</a></div>
      <div><b>Apps</b><a href="${root}/omxplorer/">omxplorer</a><a href="${root}/omxconsole/">omxconsole</a><a href="${root}/omxplay/">omxplay</a><a href="${root}/omxome/">omxome</a><a href="${root}/omxfilm/">omxfilm</a></div>
      <div><b>Research</b><a href="${root}/research/#r-data">Data</a><a href="${root}/research/#r-intel">Intelligence</a><a href="${root}/research/#r-inter">Interaction</a><a href="${root}/research/#research-log">Research log</a></div>
      <div><b>Docs</b><a href="${root}/omxcore/wiki/">omxcore wiki</a><a href="${root}/omxcode/wiki/">omxcode wiki</a><a href="${root}/omxplorer/wiki/">omxplorer wiki</a><a href="https://github.com/abhisheksreesaila">GitHub</a></div>
      <p class="legal">omxlabs is an independent research lab in San Francisco. Mojo and MAX are trademarks of Modular Inc. Robot footage: DROID (Khazatsky et al., 2024), CC BY 4.0.</p>
    </div>`;
  }

  // Dropdown menu exclusivity & dismiss
  const menusEl = [...document.querySelectorAll(".menu")];
  for (const m of menusEl) m.addEventListener("toggle", () => { if (m.open) for (const o of menusEl) if (o !== m) o.open = false; });
  document.addEventListener("click", e => { if (!e.target.closest(".menu")) for (const m of menusEl) m.open = false; });
  document.addEventListener("keydown", e => { if (e.key === "Escape") for (const m of menusEl) m.open = false; });

  // Light / Night toggle
  const tbtn = document.getElementById("theme-toggle");
  const night = () => html.dataset.theme ? html.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;   // no choice made: the computer's setting is what shows
  const syncThemeBtn = () => {
    if (!tbtn) return;
    const isDark = night();
    tbtn.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${isDark
      ? '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3 7 7M17 17l1.7 1.7M18.7 5.3 17 7M7 17l-1.7 1.7"/>'
      : '<path d="M20 14.2A8.2 8.2 0 0 1 9.8 4a8.2 8.2 0 1 0 10.2 10.2z"/>'}</svg>`;      // the icon shows where a click goes: the sun at night, the moon by day
    tbtn.title = isDark ? "Light colours" : "Night colours";
    tbtn.setAttribute("aria-label", tbtn.title);
  };
  syncThemeBtn();
  if (tbtn) {
    tbtn.onclick = () => {
      const next = night() ? "light" : "dark";
      html.dataset.theme = next;
      try { localStorage.setItem("omxV4Theme", next); } catch {}
      syncThemeBtn();
    };
  }

  // Mobile stacking table labels
  for (const tbl of document.querySelectorAll("table.stack")) {
    const hdr = tbl.rows[0];
    if (!hdr) continue;
    for (const row of tbl.querySelectorAll("tr:not(.grp)")) {
      let col = 0;
      for (const cell of row.cells) {
        if (hdr.cells[col]) cell.dataset.l = hdr.cells[col].textContent || "";
        col += cell.colSpan || 1;
      }
    }
  }

  // Play/pause, hero reel swappers, copy buttons
  document.addEventListener("click", e => {
    const p = e.target.closest("[data-pause]");
    if (p) {
      const v = p.closest(".stage")?.querySelector("video");
      if (v) { if (v.paused) { v.play().catch(() => {}); p.textContent = "Pause"; } else { v.pause(); p.textContent = "Play"; } }
    }
    const sImg = e.target.closest("[data-swap-img]");
    if (sImg) {
      const im = document.getElementById(sImg.dataset.swapImg), vi = document.getElementById(sImg.dataset.swapVid);
      if (im && vi) {
        const showV = vi.style.display === "none";
        im.style.display = showV ? "none" : "block";
        vi.style.display = showV ? "block" : "none";
        if (showV) vi.play().catch(() => {}); else vi.pause();
        sImg.textContent = showV ? sImg.dataset.alt : sImg.dataset.label;
      }
    }
    const sSrc = e.target.closest("[data-swap-src]");
    if (sSrc) {
      const vi = document.getElementById(sSrc.dataset.swapSrc);
      if (vi) {
        const isB = sSrc.dataset.mode === "b";
        sSrc.dataset.mode = isB ? "a" : "b";
        vi.src = isB ? sSrc.dataset.srcA : sSrc.dataset.srcB;
        vi.poster = isB ? sSrc.dataset.posterA : sSrc.dataset.posterB;
        vi.play().catch(() => {});
        sSrc.textContent = isB ? sSrc.dataset.label : sSrc.dataset.alt;
      }
    }
    const c = !html.classList.contains("oq-root") && e.target.closest("[data-copy]");
    if (c) navigator.clipboard?.writeText(c.dataset.copy).then(() => { c.textContent = "Copied"; setTimeout(() => c.textContent = "Copy", 1400); }, () => {});
  });

  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    for (const v of document.querySelectorAll("video")) { v.removeAttribute("autoplay"); v.pause(); }
  }

  const ownParts = html.classList.contains("oq-root");      // a wiki page with its own stylesheet has its own copy buttons
  for (const pre of ownParts ? [] : document.querySelectorAll("pre")) {
    if (pre.querySelector(".cp")) continue;
    const b = document.createElement("button"); b.type = "button"; b.className = "cp"; b.textContent = "Copy";
    b.onclick = () => {
      const code = pre.querySelector("code") || pre;
      navigator.clipboard?.writeText(code.textContent).then(() => { b.textContent = "Copied"; setTimeout(() => b.textContent = "Copy", 1400); }, () => {});
    };
    pre.append(b);
  }

  for (const t of document.querySelectorAll("[data-tabs]")) {
    const panes = t.nextElementSibling?.querySelectorAll("pre[data-p]") || [];
    t.addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return;
      for (const x of t.children) x.setAttribute("aria-selected", String(x === b));
      for (const p of panes) p.hidden = p.dataset.p !== b.dataset.t;
    });
  }

  // Responsive wiki TOC
  const tocs = document.querySelectorAll(".wiki-toc");
  if (tocs.length) {
    const wide = matchMedia("(min-width: 1001px)");
    const syncToc = () => { for (const d of tocs) d.open = wide.matches; };
    wide.addEventListener("change", syncToc); syncToc();
  }

  // Interactive per-query TPC-H SVG dot plot (omxcore/index.html)
  const svg = document.querySelector("svg#race");
  if (svg) {
    const RACE = {
      m4:[[338.2,17.8],[12.7,13.3],[252.8,81.4],[46.0,33.0],[214.3,52.0],[164.1,7.0],[215.5,45.5],[229.2,51.0],[407.1,230.4],[209.7,59.6],[10.1,12.4],[124.0,64.5],[203.5,190.2],[45.4,24.6],[33.2,33.2],[55.3,52.1],[47.4,36.2],[211.8,110.7],[89.5,12.5],[45.8,36.2],[123.6,145.4],[27.2,17.7]],
      l4:[[430.7,7.1],[33.6,30.7],[146.1,94.0],[163.6,37.2],[154.1,60.0],[49.9,2.5],[145.5,74.8],[139.7,92.9],[519.1,392.6],[396.4,69.3],[29.6,10.6],[156.9,34.3],[386.4,322.1],[117.7,24.7],[90.0,28.9],[151.7,115.5],[129.8,61.6],[482.5,152.8],[203.1,12.9],[123.9,53.9],[320.1,214.1],[84.9,66.8]]
    };
    let machine = "m4";
    const draw = () => {
      const W = svg.clientWidth || 720, ROW = 19, H = 22 * ROW + 24, L = 34, R = 64;
      const x = v => L + (W - L - R) * Math.log10(v) / Math.log10(2000);
      let out = "";
      for (const [t, lab] of [[1,"1 ms"],[10,"10 ms"],[100,"100 ms"],[1000,"1 s"]])
        out += `<line class="g" x1="${x(t)}" x2="${x(t)}" y1="0" y2="${22*ROW}"/><text x="${x(t)}" y="${22*ROW+16}" text-anchor="middle">${lab}</text>`;
      RACE[machine].forEach(([d, o], i) => {
        const y = i * ROW + ROW / 2;
        out += `<text x="4" y="${y+4}">Q${i+1}</text><line class="ln" x1="${x(o)}" x2="${x(d)}" y1="${y}" y2="${y}"/><circle class="d" cx="${x(d)}" cy="${y}" r="4.5"/><circle class="o" cx="${x(o)}" cy="${y}" r="5"/><text x="${W-4}" y="${y+4}" text-anchor="end">${o < d ? (d/o).toFixed(1) + "×" : "DuckDB"}</text>`;
      });
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("height", String(H)); svg.innerHTML = out;
    };
    for (const b of document.querySelectorAll("[data-m]")) {
      b.onclick = () => {
        machine = b.dataset.m;
        for (const o of document.querySelectorAll("[data-m]")) o.setAttribute("aria-pressed", String(o === b));
        draw();
      };
    }
    new ResizeObserver(draw).observe(svg);
    draw();
  }
})();
