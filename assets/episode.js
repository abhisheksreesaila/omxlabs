// Each frame of the source video has one gripper reading at 15 Hz.
(async () => {
  const panel = document.querySelector('#episode');
  const video = panel.querySelector('video');
  const slider = panel.querySelector('input');
  const play = panel.querySelector('.play-clip');
  const time = panel.querySelector('time');
  const value = panel.querySelector('output');
  const markers = panel.querySelectorAll('[data-frame]');
  const fallback = panel.querySelector('.clip-error');
  function fail() {
    fallback.hidden = false;
    panel.querySelector('.readings').hidden = true;
    video.controls = true;
  }
  video.addEventListener('error', fail);
  try {
    const response = await fetch('omxplorer/grip-v1/trace.json');
    if (!response.ok) throw Error('Missing trace');
    const {fps, gripper} = await response.json();
    const last = gripper.length - 1;
    slider.max = last;
    panel.querySelector('polyline').setAttribute('points', gripper.map((g,i) =>
      (1000*i/last).toFixed(2) + ',' + (56 - g*50).toFixed(2)).join(' '));

    function display(i) {
      slider.value = i;
      const stamp = (i/fps).toFixed(2);
      time.textContent = stamp + ' s';
      time.dateTime = 'PT' + stamp + 'S';
      value.textContent = gripper[i].toFixed(3);
      slider.setAttribute('aria-valuetext', stamp + ' seconds, gripper ' + value.textContent);
      panel.style.setProperty('--point', (100*i/last) + '%');
      markers.forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.frame === i)));
    }
    function jump(i) {
      video.pause();
      // Seek into the frame, avoiding boundary rounding in the decoder.
      video.currentTime = (i + 0.25)/fps;
      display(i);
    }
    slider.oninput = () => jump(+slider.value);
    markers.forEach(b => b.onclick = () => jump(+b.dataset.frame));
    play.onclick = () => {
      if (!video.paused) return video.pause();
      if (video.ended || +slider.value === last) video.currentTime = 0;
      video.play().catch(e => { if (e.name !== 'AbortError') fail(); });
    };
    let tick;
    function paint() {
      display(Math.min(last, Math.floor(video.currentTime*fps)));
      if (!video.paused) tick = requestAnimationFrame(paint);
    }
    video.onplay = () => { play.textContent = 'Pause'; paint(); };
    video.onpause = () => { cancelAnimationFrame(tick); play.textContent = 'Play'; };
    new IntersectionObserver(([e]) => { if (!e.isIntersecting) video.pause(); }).observe(panel);
    document.querySelectorAll('[data-film-open]').forEach(a => a.addEventListener('click', () => video.pause()));
    if (video.error) return fail();
    jump(+slider.value);
    video.controls = false;
    panel.querySelector('.readings').hidden = false;
  } catch { fail(); }
})();
