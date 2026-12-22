// Prototype (案3): long tables in the design doc show their first rows; the rest open with a button.
(() => {
	if (!location.pathname.includes('/architecture/design/')) return;
	const KEEP = 5, MIN = 9;
	for (const table of document.querySelectorAll('.sl-markdown-content table')) {
		if (table.closest('.annot') || table.previousElementSibling?.classList.contains('annot')) continue; // screen spec: keep numbers next to the picture
		const rows = [...table.tBodies[0]?.rows ?? []];
		if (rows.length < MIN) continue;
		const rest = rows.slice(KEEP);
		rest.forEach((r) => r.classList.add('fold-hidden'));
		const b = document.createElement('button');
		b.type = 'button'; b.className = 'fold-more';
		const label = (open) => open ? '折りたたむ' : `残りの ${rest.length} 行を見る（全 ${rows.length} 行）`;
		b.textContent = label(false); b.setAttribute('aria-expanded', 'false');
		b.addEventListener('click', () => {
			const open = b.getAttribute('aria-expanded') !== 'true';
			rest.forEach((r) => r.classList.toggle('fold-hidden', !open));
			b.textContent = label(open); b.setAttribute('aria-expanded', String(open));
		});
		table.after(b);
	}
})();
// Cards rise gently as they come into view.
(() => {
	if (!location.pathname.includes('/architecture/design/') || !('IntersectionObserver' in window)) return;
	const els = document.querySelectorAll('.paths-pick .shell, .smap:not(.smap--mini), .sl-markdown-content .parts a');
	const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
	els.forEach((el, i) => { el.classList.add('reveal'); el.style.transitionDelay = `${(i % 4) * 70}ms`; io.observe(el); });
})();
// Left list: mark the pages already read (kept in this browser only).
(() => {
	if (!location.pathname.includes('/architecture/design/')) return;
	const KEY = 'smabo-design-seen';
	let seen = [];
	try { seen = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch {}
	const here = location.pathname.replace(/\/?$/, '/');
	if (!seen.includes(here)) { seen.push(here); try { localStorage.setItem(KEY, JSON.stringify(seen)); } catch {} }
	for (const a of document.querySelectorAll('nav.sidebar a[data-n]')) {
		const p = new URL(a.href, location.href).pathname.replace(/\/?$/, '/');
		if (seen.includes(p) && p !== here) a.classList.add('seen');
	}
})();
// Right TOC: headings above the reading place are shown as read.
(() => {
	const toc = document.querySelector('.right-sidebar starlight-toc');
	if (!toc) return;
	const mark = () => {
		const links = [...toc.querySelectorAll('a')];
		const i = links.findIndex((a) => a.getAttribute('aria-current') === 'true');
		links.forEach((a, n) => a.classList.toggle('toc-done', i > -1 && n < i));
	};
	new MutationObserver(mark).observe(toc, { subtree: true, attributes: true, attributeFilter: ['aria-current'] });
	mark();
})();
// Page contents: boxed at the top; once the box scrolls away, the right column shows it.
(() => {
	const box = document.querySelector('.ptoc--box');
	if (!box) return;
	// like Wikipedia: after the opening (main points, first paragraphs), before the first section
	const h2 = document.querySelector('.sl-markdown-content h2');
	if (h2) (h2.closest('.sl-heading-wrapper') ?? h2).before(box);
	const root = document.documentElement;
	new IntersectionObserver(([e]) => {
		const past = !e.isIntersecting && e.boundingClientRect.top < 0;
		root.toggleAttribute('data-toc-past', past);
	}, { rootMargin: '-80px 0px 0px 0px' }).observe(box);
	// mark the heading being read
	const side = [...document.querySelectorAll('.ptoc--side a, .ptoc--bar a')].filter((a, n, all) => all.findIndex((b) => b.dataset.slug === a.dataset.slug) === n);
	const both = [...document.querySelectorAll('.ptoc--side a, .ptoc--bar a')];
	const bar = document.querySelector('.ptoc-bar');
	if (bar) document.body.append(bar); // out of the page column, so it sits right under the header
	const now = bar?.querySelector('.ptoc-bar-now');
	const heads = side.map((a) => document.getElementById(a.dataset.slug)).filter(Boolean);
	const mark = (id) => {
		const i = side.findIndex((a) => a.dataset.slug === id);
		both.forEach((a) => { const n = side.findIndex((s) => s.dataset.slug === a.dataset.slug); if (n === i) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); a.classList.toggle('done', n < i); });
		if (now && side[i]) now.textContent = side[i].lastChild.textContent;
	};
	// the last heading above 40% of the screen is the one being read
	const update = () => {
		const line = innerHeight * 0.4;
		let cur = heads[0];
		for (const h of heads) { if (h.getBoundingClientRect().top < line) cur = h; else break; }
		if (cur) mark(cur.id);
	};
	const io = new IntersectionObserver(update, { threshold: [0, 1], rootMargin: '0px 0px -60% 0px' });
	heads.forEach((h) => io.observe(h));
	update();
	// the bar: how far the page has been read; a choice closes it
	if (bar) {
		let ticking = false;
		const read = () => { ticking = false; const max = document.documentElement.scrollHeight - innerHeight; bar.style.setProperty('--read', `${max > 0 ? Math.min(100, (scrollY / max) * 100) : 0}%`); };
		addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(read); } }, { passive: true });
		read();
		bar.addEventListener('click', (e) => { if (e.target instanceof Element && e.target.closest('a')) bar.open = false; });
	}
})();

// Table N under each table on English pages (Japanese pages get 表 N from the build, remark-figrefs)
(() => {
	const en = document.documentElement.lang.startsWith('en');
	if (!en) return;
	document.querySelectorAll('.sl-markdown-content table').forEach((tb, i) => {
		const box = tb.parentElement?.matches('.sl-markdown-content > div, .table-wrap') ? tb.parentElement : tb;
		const cap = document.createElement('p');
		cap.className = 'tbl-cap';
		cap.textContent = `${en ? 'Table' : '表'} ${i + 1}`;
		box.after(cap);
	});
})();
