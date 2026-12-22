// 図・表を位置で指さない（「下の図」「上記の表」など）。番号（@fig-…・@tbl-…）で指す。

const WORDS = /(上記|下記|前述|後述|上図|下図|(?:上|下|次|以下|右|左)の(?:図|表))/g;
export default function (context) {
	const { Syntax, RuleError, report, getSource } = context;
	return {
		[Syntax.Str](node) {
			const text = getSource(node);
			for (const m of text.matchAll(WORDS)) {
				report(node, new RuleError(`「${m[1]}」のように位置で指さず、番号（@fig-…・@tbl-…）で指してください`, { index: m.index }));
			}
		},
	};
};
