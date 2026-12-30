// A wiki page's colours follow the site's light / night choice ("omxV4Theme", or the computer's setting). Runs in <head>, before the page is drawn.
(() => {
  const r = document.documentElement;
  let saved = "";
  try { saved = localStorage.getItem("omxV4Theme") || ""; } catch {}
  let shown = "";
  const wear = () => {
    const t = r.dataset.theme === "dark" ? "dark" : "light";
    if (t === shown) return;
    if (r.classList.contains("oq-root")) { r.classList.toggle("oq-night", t === "dark"); r.classList.toggle("oq-light", t === "light"); }
    if (shown) document.dispatchEvent(new Event("themechange"));      // charts drawn with real colours draw again
    shown = t;
  };
  r.dataset.theme = saved === "dark" || saved === "light" ? saved : matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  wear();
  new MutationObserver(wear).observe(r, { attributeFilter: ["data-theme"] });

  // the sidebar stays where it was when the page on the right changes
  const KEY = "omxWikiScroll:" + r.dataset.wiki;
  document.addEventListener("DOMContentLoaded", () => {
    const bar = document.querySelector(".wiki-nav"); if (!bar) return;
    try { bar.scrollTop = +sessionStorage.getItem(KEY) || 0; } catch {}
    const on = bar.querySelector(".on"), b = bar.getBoundingClientRect(), o = on?.getBoundingClientRect();
    if (o && (o.top < b.top || o.bottom > b.bottom)) bar.scrollTop += o.top - b.top - 80;
    addEventListener("pagehide", () => { try { sessionStorage.setItem(KEY, bar.scrollTop); } catch {} });
  });
})();
