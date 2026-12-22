// What the design document's navigation is made of: the sections (tabs in the header),
// the chapters in each, the map of smabo, and the reading paths on the top page.
export const BASE = '/architecture/design/';

export type Chapter = [string, [string, string][]];
export type Section = { key: string; label: string; sub: string; chapters: Chapter[] };

export const SECTIONS: Section[] = [
	{ key: 'know', label: '知る', sub: '何のためにあり、どんな部品でできているか', chapters: [
		['1. はじめに', [['', 'はじめに']]],
		['2. 要件', [['usecases', 'ユースケース'], ['functional', '機能要件'], ['non-functional', '非機能要件'], ['environment', '環境要件と技術選定'], ['standards', '規格との関係']]],
		['3. 全体の構成', [['components', '部品の役割'], ['deployment', '動かす場所の構成'], ['startup', 'システム起動構成']]],
	] },
	{ key: 'how', label: 'しくみ', sub: '部品どうしの約束と、機能の動き方', chapters: [
		['4. 通信', [['communication', '通信のしくみ'], ['connect', 'つなぐときの流れ'], ['routing', '振り分けと操作権'], ['config-relay', '設定の中継'], ['topics', 'トピックとメッセージ']]],
		['5. 機能', [['robot-info', '関節・走行・センサー'], ['vision', '画像処理'], ['speech', '音声'], ['llm', 'LLM と MCP'], ['security', 'セキュリティ']]],
		['6. 画面', [['screens', '画面仕様']]],
		['7. 外部のプログラム', [['external-programs', '外部のプログラムの作り方'], ['smabo-ros', 'smabo-ros'], ['smabo-ros-tuning', 'smabo-ros の調整']]],
	] },
	{ key: 'inside', label: '部品の中', sub: '1 つの部品の中だけで変えられる作り', chapters: [
		['8. 部品の中', [['app', 'smabo-app'], ['web', 'smabo-web'], ['sim', 'smabo-sim']]],
		['9. ESP32 の中', [['esp32', '構成'], ['esp32-flows', '動き'], ['esp32-protocol', '通信'], ['esp32-config', '設定'], ['esp32-hardware', 'ハードウェア']]],
	] },
	{ key: 'ref', label: '資料', sub: '決まり・図集・判断の記録', chapters: [
		['10. 開発の決まり', [['testing', 'テスト方針'], ['coding', 'コーディング規約'], ['static-analysis', '静的解析']]],
		['11. シーケンス図集', [['guide-flows', 'ガイドの流れ（一覧）'], ['guide-flows-basic', 'ガイド: 基礎'], ['guide-flows-transform', 'ガイド: 変形'], ['guide-flows-extension', 'ガイド: 機能拡張'], ['security-flows', '攻撃ごとの流れ']]],
		['12. 判断と課題', [['decisions', '設計の判断'], ['limits', '制限と残っている課題']]],
		['13. その他', [['about-this-doc', 'この設計書の作り方']]],
	] },
];

export const href = (slug: string) => BASE + (slug ? `${slug}/` : '');
export const title = (slug: string) => {
	for (const s of SECTIONS) for (const [, pages] of s.chapters) for (const [k, t] of pages) if (k === slug) return t;
	return slug;
};
export const sectionOf = (slug: string) =>
	SECTIONS.find((s) => s.chapters.some(([, pages]) => pages.some(([k]) => k === slug))) ?? SECTIONS[0];

// ── the map of smabo ──
export type NodeKey = 'web' | 'mcp' | 'app' | 'esp32' | 'sim' | 'ext' | 'llm';
export const NODES: { key: NodeKey; name: string; what: string; x: number; y: number; to: string; kind: string; opt?: boolean }[] = [
	{ key: 'web', name: 'smabo-web', what: '操作と設定の画面', x: 20, y: 22, to: 'web', kind: 'screen' },
	{ key: 'mcp', name: '外の AI アプリ', what: 'MCP でつなぐ', x: 20, y: 118, to: 'llm', kind: 'ext', opt: true },
	{ key: 'app', name: 'smabo-app', what: 'サーバー・顔・センサー', x: 250, y: 60, to: 'app', kind: 'server' },
	{ key: 'esp32', name: 'smabo-esp32', what: 'モーター・サーボ', x: 480, y: 22, to: 'esp32', kind: 'robot' },
	{ key: 'sim', name: 'smabo-sim', what: '実機の代わり', x: 480, y: 118, to: 'sim', kind: 'robot', opt: true },
	{ key: 'ext', name: '外部のプログラム', what: '例: smabo-ros', x: 160, y: 196, to: 'external-programs', kind: 'ext', opt: true },
	{ key: 'llm', name: 'LLM のサービス', what: 'クラウドか PC', x: 340, y: 196, to: 'llm', kind: 'ext', opt: true },
];
export const EDGES: [NodeKey, NodeKey][] = [['web', 'app'], ['mcp', 'app'], ['app', 'esp32'], ['app', 'sim'], ['app', 'ext'], ['app', 'llm']];

const ALL: NodeKey[] = ['web', 'mcp', 'app', 'esp32', 'sim', 'ext', 'llm'];
/** Which parts of smabo each page is about ('all': the whole of it). */
export const WHERE: Record<string, NodeKey[] | 'all'> = {
	usecases: 'all', functional: 'all', 'non-functional': 'all', environment: 'all', standards: 'all',
	components: 'all', deployment: 'all', startup: 'all',
	communication: 'all', connect: ['web', 'app', 'esp32', 'ext'], routing: ['web', 'app', 'esp32', 'ext'],
	'config-relay': ['web', 'app', 'esp32'], topics: 'all',
	'robot-info': ['app', 'esp32'], vision: ['app', 'web'], speech: ['app'], llm: ['app', 'llm', 'mcp'], security: 'all',
	screens: ['web', 'app', 'ext', 'sim'],
	'external-programs': ['app', 'ext'], 'smabo-ros': ['ext'], 'smabo-ros-tuning': ['ext'],
	app: ['app'], web: ['web'], sim: ['sim', 'app'],
	esp32: ['esp32'], 'esp32-flows': ['esp32'], 'esp32-protocol': ['esp32', 'app'], 'esp32-config': ['esp32'], 'esp32-hardware': ['esp32'],
	testing: 'all', coding: 'all', 'static-analysis': 'all',
	'guide-flows': 'all', 'guide-flows-basic': 'all', 'guide-flows-transform': ['app', 'esp32', 'web'], 'guide-flows-extension': ['app', 'ext', 'esp32'], 'security-flows': 'all',
	decisions: 'all', limits: 'all',
};
export const lit = (slug: string): NodeKey[] => {
	const w = WHERE[slug];
	return w === 'all' ? ALL : w ?? [];
};

// ── reading paths on the top page ──
export const PATHS: { key: string; icon: string; label: string; who: string; steps: [string, string][] }[] = [
	{ key: 'know', icon: '🤖', label: 'smabo を知りたい', who: '初めて読む人', steps: [
		['usecases', '誰が何に使うか'], ['components', 'どんな部品でできているか'], ['communication', '部品がどうつながるか'], ['screens', 'どんな画面があるか'], ['decisions', 'なぜこの作りにしたか'],
	] },
	{ key: 'use', icon: '🎮', label: '動かしたい', who: 'smabo を使う人', steps: [
		['environment', '要る機器と版'], ['deployment', 'どこで何が動くか'], ['startup', '起動の順番'], ['screens', '画面の使い方'], ['robot-info', '走行・アーム・センサー'], ['llm', 'LLM と話す'],
	] },
	{ key: 'connect', icon: '🔌', label: 'プログラムをつなぎたい', who: '外部のプログラムを作る人', steps: [
		['communication', 'つなぎ先とプロトコル'], ['connect', 'つないでから流れ始めるまで'], ['routing', '誰に配られ、どの指令が通るか'], ['topics', 'トピックとメッセージの一覧'], ['external-programs', '作り方とテンプレート'], ['smabo-ros', '実例: smabo-ros'],
	] },
	{ key: 'fix', icon: '🛠️', label: '部品を直したい', who: 'smabo の部品を直す人', steps: [
		['components', '部品の役割と境目'], ['app', 'smabo-app の中'], ['web', 'smabo-web の中'], ['esp32', 'ESP32 の中'], ['testing', 'テストのしかた'], ['coding', '書き方の決まり'],
	] },
];
