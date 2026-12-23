// The robot recording on the home page: one gripper reading per video frame, at 15 Hz. If anything fails to load, the plain video stays usable.
(async () => {
  const clip = document.querySelector("#clip"), video = clip.querySelector("video"), slider = clip.querySelector("input");
  const time = clip.querySelector("time"), state = clip.querySelector("#state"), play = clip.querySelector(".play");
  const marks = [...clip.querySelectorAll("[data-f]")];
  const fail = () => { clip.classList.remove("ready"); video.controls = true; };
  video.addEventListener("error", fail);
  try {
    const r = await fetch("omxplorer/grip-v1/trace.json");
    if (!r.ok) throw Error("no trace");
    const { fps, gripper } = await r.json(), last = gripper.length - 1;
    slider.max = last;
    clip.querySelector("polyline").setAttribute("points", gripper.map((g, i) => 1000 * i / last + "," + (56 - 52 * g)).join(" "));
    const show = i => {
      slider.value = i;
      clip.style.setProperty("--p", 100 * i / last + "%");
      time.textContent = (i / fps).toFixed(2) + " s";
      state.textContent = i < 80 ? "The gripper is open" : i < 191 ? "The gripper is holding the shirt" : i < 203 ? "The gripper starts to open" : "The shirt is released";
      slider.setAttribute("aria-valuetext", time.textContent + ". " + state.textContent);
      marks.forEach(b => b.setAttribute("aria-pressed", String(+b.dataset.f === i)));
    };
    const jump = i => { video.pause(); video.currentTime = (i + .25) / fps; show(i); };   // a quarter frame in, clear of the decoder's rounding
    slider.oninput = () => jump(+slider.value);
    marks.forEach(b => b.onclick = () => jump(+b.dataset.f));
    play.onclick = () => {
      if (!video.paused) return video.pause();
      if (video.ended || +slider.value === last) video.currentTime = 0;
      video.play().catch(e => { if (e.name !== "AbortError") fail(); });
    };
    let tick;
    const paint = () => { show(Math.min(last, Math.floor(video.currentTime * fps))); if (!video.paused) tick = requestAnimationFrame(paint); };
    video.onplay = () => { play.textContent = "Pause"; paint(); };
    video.onpause = () => { cancelAnimationFrame(tick); play.textContent = "Play"; };
    new IntersectionObserver(([e]) => { if (!e.isIntersecting) video.pause(); }).observe(clip);
    if (video.error) return fail();
    jump(191);
    video.controls = false;
    clip.classList.add("ready");
  } catch { fail(); }
})();
