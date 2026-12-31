// Top page: the introduction video, cut into its scenes (a carousel).
//
// Markup (in the hero of index.md):
//   <div class="hero-slides" data-dir="/video/intro/top/" data-clips="01-phone,02-teaser,…">
//     <video src="/video/intro/top/01-phone.mp4" …></video>   ← shown without JS
//   </div>
//
// Swipe sideways (or click a dot) to move to another scene; past the last, the first comes back. Only the scene
// in view plays, from the moment more than half of it is in view; when it
// ends, the next one comes in, and after the last the first. The first scene
// loads first, then all the others.
//
// data-dir-sp: the tall clips, used while the window is narrower than 768 px
// (a phone held upright); the wide ones (data-dir) from 768 px.

(function () {
  const root = document.querySelector('.hero-slides');
  if (!root) return;
  const narrow = matchMedia('(max-width: 767px)');
  const pick = () => (narrow.matches && root.dataset.dirSp) || root.dataset.dir;
  let dir = pick();
  const clips = root.dataset.clips.split(',');
  const ja = document.documentElement.lang.startsWith('ja');

  const track = document.createElement('div');
  track.className = 'hero-slides__track';
  const dots = document.createElement('div');
  dots.className = 'hero-slides__dots';

  const videos = clips.map((name, i) => {
    const slide = document.createElement('div');
    slide.className = 'hero-slides__slide';
    const v = document.createElement('video');
    v.muted = true;
    v.playsInline = true;
    v.preload = 'none';
    v.dataset.src = `${dir}${name}.mp4`;
    v.setAttribute('aria-label', root.getAttribute('aria-label') + ` (${i + 1} / ${clips.length})`);
    v.addEventListener('ended', () => { if (i === current) go(i + 1); });
    slide.append(v);
    track.append(slide);

    const dot = document.createElement('button');
    dot.type = 'button';
    dot.setAttribute('aria-label', ja ? `${i + 1} 番目の動画` : `Video ${i + 1}`);
    dot.addEventListener('click', () => go(i));
    dots.append(dot);
    return v;
  });

  root.removeAttribute('aria-label');
  root.replaceChildren(track, dots);

  // the window crosses 768 px (turned sideways, resized): the other set of clips, same scene, from its start
  narrow.addEventListener('change', () => {
    const d = pick();
    if (d === dir) return;
    dir = d;
    videos.forEach((v, i) => {
      v.dataset.src = `${dir}${clips[i]}.mp4`;
      if (v.src) { v.src = v.dataset.src; v.load(); }
    });
    if (current >= 0) videos[current].play().catch(() => {});
  });

  function load(i) {
    const v = videos[i];
    if (v && !v.src) { v.src = v.dataset.src; v.preload = 'auto'; }
  }

  let current = -1;
  function show(i) {
    if (i === current) return;
    current = i;
    load(i);
    const v = videos[i];
    if (v.currentTime) v.currentTime = 0;
    v.play().catch(() => {});
    // the others wait at their first frame, so each starts at once when it comes in
    videos.forEach((o, j) => {
      if (j === i || !o.src) return;
      o.pause();
      if (o.currentTime) o.currentTime = 0;
    });
    [...dots.children].forEach((d, j) => d.setAttribute('aria-current', j === i ? 'true' : 'false'));
  }

  function go(i) {
    const n = (i + videos.length) % videos.length;
    // next door: slide over; farther (a dot, or back to the first): jump, so the scenes between do not start
    track.scrollTo({ left: n * track.clientWidth, behavior: Math.abs(n - current) > 1 ? 'instant' : 'smooth' });
  }

  // A scene starts as soon as more than half of it is in view, while the swipe is still moving.
  const seen = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) show(videos.indexOf(e.target.querySelector('video')));
  }, { root: track, threshold: 0.5 });
  [...track.children].forEach((slide) => seen.observe(slide));

  // Past either end, round to the other: swiping on from the last scene brings back the first, and
  // swiping back from the first goes to the last. The track cannot scroll past its ends, so the
  // swipe is read from the finger (or a sideways wheel / trackpad).
  // Only a swipe that starts on the last (or first) scene counts, so arriving there does not jump on.
  const last = videos.length - 1;
  let x0 = null, y0 = 0, from = -1;
  track.addEventListener('touchstart', (e) => {
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; from = current;
  }, { passive: true });
  track.addEventListener('touchend', (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy)) return;   // a tap, or scrolling the page
    if (dx < 0 && from === last) go(0);
    else if (dx > 0 && from === 0) go(last);
  }, { passive: true });
  // A trackpad swipe is a burst of wheel events; a new one starts after a pause.
  let wheelAt = 0, wheelFrom = -1, wheelDone = false;
  track.addEventListener('wheel', (e) => {
    const now = Date.now();
    if (now - wheelAt > 250) { wheelFrom = current; wheelDone = false; }
    wheelAt = now;
    if (wheelDone || Math.abs(e.deltaX) < 20 || Math.abs(e.deltaX) < Math.abs(e.deltaY)) return;
    if (e.deltaX > 0 && wheelFrom === last) { wheelDone = true; go(0); }
    else if (e.deltaX < 0 && wheelFrom === 0) { wheelDone = true; go(last); }
  }, { passive: true });

  // After the first scene can play, load the rest (all of them are small), so none waits to load.
  videos[0].addEventListener('canplay', () => videos.forEach((_, i) => load(i)), { once: true });

  show(0);
})();
