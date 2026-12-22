// 箇条書きの前に、導入の文を置く（見出しのすぐ下に箇条書きを置かない）。

export default function (context) {
	const { Syntax, RuleError, report } = context;
	return {
		[Syntax.List](node) {
			const parent = node.parent;
			if (!parent || parent.type !== Syntax.Document) return; // 入れ子の箇条書きは対象外
			const i = parent.children.indexOf(node);
			const prev = parent.children[i - 1];
			if (!prev || prev.type === Syntax.Header) {
				report(node, new RuleError('箇条書きの前に、導入の文を置いてください（例: 「次の 3 つがあります。」）'));
			}
		},
	};
};
