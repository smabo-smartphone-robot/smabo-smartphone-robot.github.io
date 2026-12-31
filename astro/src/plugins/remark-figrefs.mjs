// Labels use '-' (not ':'): Starlight parses ':name' as a Markdown directive.
// Numbers the figures and tables of the design document and turns references
// in the text into "図1" / "表1" links. Only pages under architecture/design/.
//
//   | … table … |
//   : 題 {#tbl-reload}          ← caption line right after a table or figure
//
//   本文では @tbl-reload と書く  → 表1（リンク）
//
// A figure is a Mermaid block (<pre class="mermaid">) or an image paragraph.
// Table captions go above the table, figure captions below the figure.
// The build fails when a table or figure has no caption, is never referred to,
// is referred to only after it appears, or when a reference names no label.

const CAPTION_END = /\s*\{#((fig|tbl)-[a-z0-9][a-z0-9-]*)\}\s*$/;
const REF = /@((?:fig|tbl)-[a-z0-9][a-z0-9-]*)/g;
const NAME_JA = { fig: '図', tbl: '表' };

const isFigure = (n) =>
	(n.type === 'html' && /^\s*<pre class="mermaid"/.test(n.value)) ||
	(n.type === 'paragraph' && n.children.length === 1 && n.children[0].type === 'image');

// ": 題 {#tbl:x}" → { label, kind, children (the title, inline nodes kept) }
function caption(n) {
	if (n?.type !== 'paragraph') return null;
	const first = n.children[0];
	const last = n.children[n.children.length - 1];
	if (first?.type !== 'text' || !first.value.startsWith(': ')) return null;
	if (last?.type !== 'text') return null;
	const m = last.value.match(CAPTION_END);
	if (!m) return null;
	const children = structuredClone(n.children);
	children[0].value = children[0].value.slice(2);
	const end = children[children.length - 1];
	end.value = end.value.replace(CAPTION_END, '');
	if (!end.value) children.pop();
	return { label: m[1], kind: m[2], children };
}

function walk(node, fn, parent) {
	fn(node, parent);
	if (node.children) for (const c of [...node.children]) walk(c, fn, node);
}

export default function remarkFigrefs() {
	return (tree, file) => {
		const path = String(file.path ?? file.history?.[0] ?? '');
		if (!/architecture\/design(\/|\.mdx$)/.test(path)) return;
		// English pages (the site's root) say "Figure 1" / "Table 1"; Japanese pages (/ja/) say "図1" / "表1"
		const ja = /\/docs\/ja\//.test(path);
		const NAME = ja ? NAME_JA : { fig: 'Figure ', tbl: 'Table ' };

		const problems = [];
		const items = new Map(); // label → { kind, n, offset }
		const count = { fig: 0, tbl: 0 };

		// 1. captions → numbers (top-level blocks, in page order)
		const kids = tree.children;
		for (let i = 0; i < kids.length; i++) {
			const n = kids[i];
			const isItem = n.type === 'table' || isFigure(n);
			if (!isItem) continue;
			const cap = caption(kids[i + 1]);
			const kind = n.type === 'table' ? 'tbl' : 'fig';
			const line = n.position?.start.line;
			if (!cap) {
				problems.push(`${line} 行目の${NAME[kind]}に題がありません（次の行に「: 題 {#${kind}-名前}」）`);
				continue;
			}
			if (cap.kind !== kind) problems.push(`${line} 行目: ${cap.label} は${NAME[kind]}の名札にしてください（${kind}-）`);
			if (items.has(cap.label)) problems.push(`${cap.label} が 2 回使われています`);
			const no = ++count[kind];
			items.set(cap.label, { kind, no, offset: n.position?.start.offset ?? 0, line, refs: 0 });
			const id = cap.label;
			const p = {
				type: 'paragraph',
				data: { hProperties: { className: ['figcap', `figcap-${kind}`], id } },
				children: [{ type: 'html', value: `<span class="figcap-n">${NAME[kind]}${no}</span>` }, ...cap.children],
			};
			// table: caption above; figure: caption below
			if (kind === 'tbl') { kids.splice(i + 1, 1); kids.splice(i, 0, p); i++; }
			else { kids[i + 1] = p; i++; }
		}

		// 2. references → links
		walk(tree, (n, parent) => {
			if (n.type !== 'text' || !parent || !REF.test(n.value)) return;
			REF.lastIndex = 0;
			const out = [];
			let at = 0;
			for (const m of n.value.matchAll(REF)) {
				const item = items.get(m[1]);
				if (m.index > at) out.push({ type: 'text', value: n.value.slice(at, m.index) });
				if (!item) {
					problems.push(`${n.position?.start.line} 行目: @${m[1]} の${NAME[m[1].slice(0, 3)]}がありません`);
					out.push({ type: 'text', value: m[0] });
				} else {
					item.refs++;
					const offset = n.position?.start.offset ?? 0;
					if (item.first === undefined || offset < item.first) item.first = offset;
					out.push({
						type: 'link',
						url: `#${m[1]}`,
						data: { hProperties: { className: ['xref'] } },
						children: [{ type: 'text', value: `${NAME[item.kind]}${item.no}` }],
					});
				}
				at = m.index + m[0].length;
			}
			if (at < n.value.length) out.push({ type: 'text', value: n.value.slice(at) });
			parent.children.splice(parent.children.indexOf(n), 1, ...out);
		});

		// 3. every item is referred to, before it appears
		for (const [label, it] of items) {
			if (!it.refs) problems.push(`${it.line} 行目の${NAME[it.kind]}${it.no}（${label}）を、本文で参照していません（@${label}）`);
			else if (it.first > it.offset) problems.push(`${it.line} 行目の${NAME[it.kind]}${it.no}（${label}）は、本文で参照するより前に置かれています`);
		}
		if (problems.length) {
			throw new Error(`図表の番号と参照（${path.replace(/.*\/src\//, 'src/')}）:\n  ${problems.join('\n  ')}`);
		}
	};
}
