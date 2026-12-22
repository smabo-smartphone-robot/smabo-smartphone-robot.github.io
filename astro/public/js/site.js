// smabo site behaviour on top of Starlight (ported from the old docs.js).
//
//  - 起動手順 popup: links to the startup guide open it in a modal, showing
//    only the steps the link lists in data-steps (comma-separated h2 ids).
//    Without JS the link is a normal page link.
//  - Top page: content blocks fade and rise into view as you scroll.
//  - Figures (design doc): a button shows each one at full size. Mermaid is
//    loaded from a CDN only on pages that have a `pre.mermaid` block.

(function () {
  // drawn with draw.io (tools/design-figures) or from smabo's CAD (tools/robot-figures) / written as Mermaid
  const drawn = [...document.querySelectorAll('.sl-markdown-content :is(img[src$=".drawio.svg"], img[src*="/design_robot_"])')].map((img) => {
    const fig = document.createElement('div');
    fig.className = 'drawn';
    img.replaceWith(fig);
    fig.append(img);
    return fig;
  });
  const written = document.querySelectorAll('pre.mermaid');

  // A button on each figure shows it at full size over the page.
  let box, view, home;
  function enlargeable(figures) {
    if (!box) makeBox();
    figures.forEach((fig) => {
      const wrap = document.createElement('div');
      wrap.className = 'diagram not-content';
      fig.replaceWith(wrap);
      const open = document.createElement('button');
      open.type = 'button';
      open.textContent = '拡大';
      open.addEventListener('click', () => {
        home = fig;
        view.append(fig.querySelector('svg, img'));
        document.body.style.overflow = 'hidden';
        box.showModal();
        view.scrollTo(0, 0);
      });
      wrap.append(open, fig);
    });
  }

  function makeBox() {
    box = document.createElement('dialog');
    box.className = 'diagram-box';
    box.setAttribute('aria-label', '図の拡大');
    box.innerHTML = '<button type="button">閉じる</button><div tabindex="0"></div>';
    view = box.querySelector('div');
    box.querySelector('button').addEventListener('click', () => box.close());
    box.addEventListener('click', (e) => e.target === box && box.close());
    // the drawing itself is moved, not copied: its styles and arrowheads refer to ids
    box.addEventListener('close', () => { home.append(view.firstChild); document.body.style.overflow = ''; });
    document.body.append(box);
  }

  if (drawn.length) enlargeable(drawn);
  if (!written.length) return;

  import('https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs')
    .then(({ default: mermaid }) => {
      const dark = document.documentElement.dataset.theme === 'dark';
      // colours of the site (look C): purple lines, light purple boxes
      const themeVariables = dark
        ? { primaryColor: '#25214d', primaryBorderColor: '#9d94ff', primaryTextColor: '#ececf1', textColor: '#ececf1', lineColor: '#b3adf7', secondaryColor: '#22232a', tertiaryColor: '#17181c', actorBkg: '#25214d', actorBorder: '#9d94ff', actorTextColor: '#ececf1', actorLineColor: '#a49df5', signalColor: '#9d94ff', signalTextColor: '#ececf1', labelBoxBkgColor: '#25214d', labelBoxBorderColor: '#9d94ff', labelTextColor: '#ececf1', loopTextColor: '#ececf1', noteBkgColor: '#22232a', noteBorderColor: '#4a4580', noteTextColor: '#ececf1', clusterBkg: '#1d1e24', clusterBorder: '#3a3a45', edgeLabelBackground: '#17181c' }
        : { primaryColor: '#eeecfd', primaryBorderColor: '#5b4fe0', primaryTextColor: '#17181c', textColor: '#17181c', lineColor: '#8a83e8', secondaryColor: '#f6f6f7', tertiaryColor: '#ffffff', actorBkg: '#eeecfd', actorBorder: '#5b4fe0', actorTextColor: '#17181c', actorLineColor: '#b9b4f0', signalColor: '#5b4fe0', signalTextColor: '#17181c', labelBoxBkgColor: '#eeecfd', labelBoxBorderColor: '#5b4fe0', noteBkgColor: '#f6f6f7', noteBorderColor: '#d6d3f7', noteTextColor: '#17181c', clusterBkg: '#fafafa', clusterBorder: '#e4e4e7', edgeLabelBackground: '#ffffff' };
      mermaid.initialize({ startOnLoad: false, theme: 'base', themeVariables, securityLevel: 'loose', fontFamily: 'inherit' });
      return mermaid.run({ querySelector: 'pre.mermaid' });
    })
    .then(() => {
      // Mermaid sometimes sizes a flowchart's viewBox from a layout that
      // differs from the drawn one, cutting off its bottom. Fit the viewBox
      // to what was actually drawn.
      const PAD = 8;
      document.querySelectorAll('pre.mermaid svg').forEach((svg) => {
        const b = svg.getBBox();
        if (!b.width || !b.height) return;
        const w = b.width + PAD * 2;
        svg.setAttribute('viewBox', `${b.x - PAD} ${b.y - PAD} ${w} ${b.height + PAD * 2}`);
        svg.style.maxWidth = `${w}px`;
        svg.style.setProperty('--drawn', `${w}px`); // design.css: never drawn much smaller than this
      });
      enlargeable(written);
    })
    .catch((e) => console.error('Mermaid failed to load:', e));
})();

(function () {
  const links = Array.from(document.querySelectorAll('a[data-steps][href*="/guides/startup/"]'));
  if (links.length === 0) return;
  const isEn = (document.documentElement.lang || '').startsWith('en');
  const T = isEn
    ? { label: 'Startup Procedure', close: 'Close', loading: 'Loading…', fail: 'Could not load the steps.', open: 'Open the startup page' }
    : { label: '起動手順', close: '閉じる', loading: '読み込み中…', fail: '内容を読み込めませんでした。', open: '起動手順ページを開く' };

  let overlay = null;

  function close() {
    if (!overlay) return;
    overlay.remove();
    overlay = null;
    document.body.style.overflow = '';
    document.removeEventListener('keydown', onKey);
  }
  function onKey(e) { if (e.key === 'Escape') close(); }

  const EN_STEP_IDS = {
    'smabo-appの起動': 'launch-smabo-app',
    'smabo-webを開く': 'open-smabo-web',
    'smabo-app---smabo-webの接続確認': 'smabo-app---smabo-web-connection-check',
    'smabo-app---smabo-mcuの接続確認': 'smabo-app---smabo-mcu-connection-check',
    'smabo-web---smabo-mcuの接続確認': 'smabo-web---smabo-mcu-connection-check',
    'smabo-rosの起動': 'launch-smabo-ros',
    'smabo-app---外部端末smabo-rosの接続確認': 'smabo-app---outside-device-smabo-ros-connection-check',
    'smabo-rosの操作画面を開く': 'open-smabo-ross-control-screen',
  };

  // Starlight wraps each heading in .sl-heading-wrapper; keep a section
  // (h2 + what follows) only when its id is listed.
  function filterSteps(content, steps) {
    const keep = new Set(steps.split(',').map((s) => s.trim()).filter(Boolean));
    // The English startup page has English heading ids; guides list the Japanese ones.
    for (const id of Array.from(keep)) if (EN_STEP_IDS[id]) keep.add(EN_STEP_IDS[id]);
    if (keep.size === 0) return;
    let keeping = false;
    for (const el of Array.from(content.children)) {
      const h2 = el.tagName === 'H2' ? el : el.classList.contains('level-h2') ? el.querySelector('h2') : null;
      if (h2) keeping = keep.has(h2.id);
      if (!keeping) el.remove();
    }
  }

  async function open(href, steps) {
    if (overlay) return;
    overlay = document.createElement('div');
    overlay.className = 'startup-modal';
    overlay.innerHTML =
      '<div class="startup-modal__dialog" role="dialog" aria-modal="true">' +
        '<button class="startup-modal__close" type="button">×</button>' +
        '<div class="startup-modal__body sl-markdown-content"><p class="startup-modal__loading"></p></div>' +
      '</div>';
    overlay.querySelector('[role=dialog]').setAttribute('aria-label', T.label);
    overlay.querySelector('.startup-modal__close').setAttribute('aria-label', T.close);
    overlay.querySelector('.startup-modal__loading').textContent = T.loading;
    document.body.appendChild(overlay);
    document.body.style.overflow = 'hidden';
    document.addEventListener('keydown', onKey);
    overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
    overlay.querySelector('.startup-modal__close').addEventListener('click', close);

    const body = overlay.querySelector('.startup-modal__body');
    try {
      const res = await fetch(href.split('#')[0]);
      const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
      const content = doc.querySelector('main .sl-markdown-content');
      if (!content) throw new Error('no content');
      content.querySelectorAll('.sl-anchor-link').forEach((a) => a.remove());
      if (steps) filterSteps(content, steps);
      body.innerHTML = content.innerHTML;
    } catch (err) {
      body.innerHTML = '';
      const p = document.createElement('p');
      const a = document.createElement('a');
      a.href = href;
      a.textContent = T.open;
      p.append(T.fail, a);
      body.appendChild(p);
    }
  }

  for (const a of links) {
    a.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
      e.preventDefault();
      open(a.getAttribute('href'), a.getAttribute('data-steps'));
    });
  }
})();

(function () {
  const blocks = Array.from(document.querySelectorAll(
    '.sl-markdown-content > div[style*="text-align: center"]:not(.cta-block)'
  ));
  if (blocks.length === 0 || !('IntersectionObserver' in window)) return;
  for (const b of blocks) b.classList.add('reveal');
  const observer = new IntersectionObserver((entries, obs) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('is-visible');
      obs.unobserve(entry.target);
    }
  }, { threshold: 0.15, rootMargin: '0px 0px -8% 0px' });
  for (const b of blocks) observer.observe(b);
})();

// Sections that moved to their own pages: an old link (page#section) goes to the new page.
(() => {
  const MOVED = {
    '/architecture/design/communication/': {
      'つなぐときの流れ': 'connect', '例-esp32-をつなぐとき': 'connect', '決まっていることと自由なこと': 'connect', '名前の決まり': 'connect',
      'サーバーの振り分け': 'routing', 'ロボットの機器': 'routing', '機器が複数あるとき': 'routing', '自分で作ったプログラム': 'routing',
      '操作権同時に操縦できるのは-1-つのブラウザだけ': 'routing', '結果の返る指令': 'routing', '設定の中継': 'config-relay',
    },
    '/architecture/design/components/': {
      'smabo-app': 'app', 'サーバーsmabo_hubの中身': 'app', 'アプリflutter-側の中身': 'app', 'スマホの-imu-の向き': 'app',
      'smabo-web': 'web', 'コードの構成': 'web', '走行drive-タブのキー操作': 'web', 'ジョイスティックの効き方': 'web', 'リロード後の状態保持': 'web',
      'smabo-sim': 'sim', 'シミュレータの中身': 'sim',
    },
    '/architecture/design/robot-info/': { '走った量の計算オドメトリ': 'app', 'アームの手先を動かす計算': 'app' },
  };
  const page = MOVED[location.pathname.replace(/^\/en(?=\/)/, '')];
  const hash = decodeURIComponent(location.hash.slice(1));
  const to = page && page[hash];
  if (!to) return;
  const keep = /^smabo-(app|web|sim)$/.test(hash) ? '' : location.hash;
  location.replace('/architecture/design/' + to + '/' + keep);
})();
