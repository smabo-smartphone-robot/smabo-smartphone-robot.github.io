// What the design document's navigation is made of: the sections (tabs in the header),
// the chapters in each, the map of smabo, and the reading paths on the top page.
export const BASE = '/architecture/design/';

export type Chapter = [string, [string, string][]];
export type Section = { key: string; label: string; sub: string; chapters: Chapter[] };

export const SECTIONS: Section[] = [
	{ key: 'know', label: '知る', sub: '何のためにあり、どんなコンポーネントでできているか', chapters: [
		['1. はじめに', [['', 'はじめに']]],
		['2. 要件', [['requirements-overview', '概要'], ['usecases', 'ユースケース'], ['functional', '機能要件'], ['non-functional', '非機能要件'], ['environment', '環境要件'], ['standards', '規格との関係']]],
		['3. 全体の構成', [['structure-overview', '概要'], ['components', 'コンポーネントの役割'], ['deployment', '動かす場所の構成'], ['startup', 'システム起動構成']]],
	] },
	{ key: 'how', label: 'しくみ', sub: 'コンポーネントどうしの約束と、機能の動き方', chapters: [
		['4. 通信', [['communication-overview', '概要'], ['communication', '通信のしくみ'], ['connect', 'つなぐときの流れ'], ['routing', '振り分けと操作権'], ['config-relay', '設定の中継'], ['topics', 'トピックとメッセージ']]],
		['5. セキュリティー', [['security-overview', '概要'], ['security', 'セキュリティー']]],
		['6. 機能', [['features-overview', '概要'], ['robot-info', '関節・走行・センサー'], ['vision', '画像処理'], ['speech', '音声'], ['llm', 'LLMとMCP']]],
		['7. 画面', [['screens-overview', '概要'], ['screens', '画面仕様']]],
		['8. 外部のプログラム', [['extension-overview', '概要'], ['external-programs', '外部のプログラムの作り方']]],
	] },
	{ key: 'inside', label: '中身', sub: '1 つのコンポーネントの中だけで変えられる作り', chapters: [
		['9. コンポーネントの中', [['inside-overview', '概要'], ['app', 'smabo-app'], ['web', 'smabo-web'], ['sim', 'smabo-sim'], ['smabo-ros', 'smabo-ros']]],
		['10. マイコンの中', [['mcu-overview', '概要'], ['mcu', '構成'], ['mcu-flows', '動き'], ['mcu-protocol', '通信'], ['mcu-config', '設定'], ['mcu-hardware', 'ハードウェア']]],
		['11. ハードウェア', [['hardware-overview', '概要'], ['hardware-files', '設計ファイル'], ['hardware-bom', '部品表'], ['parts', '3Dプリントの部品'], ['hardware-parts', '部品ごとの説明'], ['hardware-fit', '寸法とはめあい'], ['hardware-print', '材料と印刷'], ['hardware-verify', '組み立てと確かめ方']]],
	] },
	{ key: 'ref', label: '資料', sub: '決まり・図集・判断の記録', chapters: [
		['12. 開発の決まり', [['development-overview', '概要'], ['testing', 'テスト方針'], ['coding', 'コーディング規約'], ['patterns', '構成とデザインパターン'], ['static-analysis', '静的解析']]],
		['13. シーケンス図集', [['flows-overview', '概要'], ['guide-flows', 'ガイドの流れ（一覧）'], ['guide-flows-basic', 'ガイド: 基礎'], ['guide-flows-transform', 'ガイド: 変形'], ['guide-flows-extension', 'ガイド: 機能拡張'], ['security-flows', '攻撃ごとの流れ']]],
		['14. 判断と課題', [['decisions-overview', '概要'], ['decisions', '設計の判断'], ['tech-choices', '技術選定'], ['limits', '制限と残っている課題']]],
		['15. その他', [['principles', '設計の考え方'], ['about-this-doc', 'この設計書の作り方'], ['smabo-ros-tuning', 'smabo-rosの調整'], ['algorithms', '付録：アルゴリズムと計算式']]],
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
export type NodeKey = 'web' | 'mcp' | 'app' | 'mcu' | 'sim' | 'ext' | 'llm';
export const NODES: { key: NodeKey; name: string; what: string; x: number; y: number; to: string; kind: string; opt?: boolean }[] = [
	{ key: 'web', name: 'smabo-web', what: '操作と設定の画面', x: 20, y: 22, to: 'web', kind: 'screen' },
	{ key: 'mcp', name: '外の AI アプリ', what: 'MCP でつなぐ', x: 20, y: 118, to: 'llm', kind: 'ext', opt: true },
	{ key: 'app', name: 'smabo-app', what: 'サーバー・顔・センサー', x: 250, y: 60, to: 'app', kind: 'server' },
	{ key: 'mcu', name: 'smabo-mcu', what: 'モーター・サーボ', x: 480, y: 22, to: 'mcu', kind: 'robot' },
	{ key: 'sim', name: 'smabo-sim', what: '実機の代わり', x: 480, y: 118, to: 'sim', kind: 'robot', opt: true },
	{ key: 'ext', name: '外部のプログラム', what: '例: smabo-ros', x: 160, y: 196, to: 'external-programs', kind: 'ext', opt: true },
	{ key: 'llm', name: 'LLM のサービス', what: 'クラウドか PC', x: 340, y: 196, to: 'llm', kind: 'ext', opt: true },
];
export const EDGES: [NodeKey, NodeKey][] = [['web', 'app'], ['mcp', 'app'], ['app', 'mcu'], ['app', 'sim'], ['app', 'ext'], ['app', 'llm']];

const ALL: NodeKey[] = ['web', 'mcp', 'app', 'mcu', 'sim', 'ext', 'llm'];
/** Which parts of smabo each page is about ('all': the whole of it). */
export const WHERE: Record<string, NodeKey[] | 'all'> = {
	usecases: 'all', functional: 'all', 'non-functional': 'all', environment: 'all', standards: 'all',
	components: 'all', deployment: 'all', startup: 'all',
	communication: 'all', connect: ['web', 'app', 'mcu', 'ext'], routing: ['web', 'app', 'mcu', 'ext'],
	'config-relay': ['web', 'app', 'mcu'], topics: 'all',
	'robot-info': ['app', 'mcu', 'web', 'ext'], vision: ['app', 'web'], speech: ['app', 'web', 'ext'], llm: ['app', 'llm', 'mcp', 'web', 'ext'], security: 'all',
	screens: ['web', 'app', 'ext', 'sim'],
	'external-programs': ['app', 'ext'], 'smabo-ros': ['ext'], 'smabo-ros-tuning': ['ext'],
	app: ['app'], web: ['web'], sim: ['sim', 'app'],
	mcu: ['mcu'], 'mcu-flows': ['mcu'], 'mcu-protocol': ['mcu', 'app'], 'mcu-config': ['mcu'], 'mcu-hardware': ['mcu'],
	'hardware-overview': ['mcu'], 'hardware-files': ['mcu'], 'hardware-bom': ['mcu'], parts: ['mcu'], 'hardware-parts': ['mcu'], 'hardware-fit': ['mcu'], 'hardware-print': ['mcu'], 'hardware-verify': ['mcu'],
	testing: 'all', coding: 'all', patterns: 'all', 'static-analysis': 'all',
	'guide-flows': 'all', 'guide-flows-basic': 'all', 'guide-flows-transform': ['app', 'mcu', 'web'], 'guide-flows-extension': ['app', 'ext', 'mcu'], 'security-flows': 'all',
	decisions: 'all', 'tech-choices': 'all', limits: 'all',
	'requirements-overview': 'all', 'structure-overview': 'all', 'communication-overview': 'all', 'security-overview': 'all', 'features-overview': ['app', 'mcu', 'web', 'ext', 'llm', 'mcp'], 'screens-overview': ['web', 'app', 'ext', 'sim'], 'extension-overview': ['app', 'ext'], 'inside-overview': ['app', 'web', 'sim', 'ext'], 'mcu-overview': ['mcu'], 'development-overview': 'all', 'flows-overview': 'all', 'decisions-overview': 'all',
};
/** A component's own first page, and the feature pages (chapter 5) that touch it. */
const OWN: Record<string, NodeKey> = { app: 'app', web: 'web', sim: 'sim', mcu: 'mcu', 'smabo-ros': 'ext' };
export const features = (slug: string): [string, string][] => {
	const key = OWN[slug];
	if (!key) return [];
	const pages = SECTIONS.flatMap((s) => s.chapters).find(([c]) => /^\d+\. 機能$/.test(c))?.[1] ?? [];
	return pages.filter(([k]) => !k.endsWith('-overview') && lit(k).includes(key));
};
export const lit = (slug: string): NodeKey[] => {
	const w = WHERE[slug];
	return w === 'all' ? ALL : w ?? [];
};

// ── reading paths on the top page ──
export const PATHS: { key: string; label: string; who: string; steps: [string, string][] }[] = [
	{ key: 'know', label: 'smabo を知りたい', who: '初めて読む人', steps: [
		['usecases', '誰が何に使うか'], ['components', 'どんなコンポーネントでできているか'], ['communication', 'コンポーネントがどうつながるか'], ['screens', 'どんな画面があるか'], ['decisions', 'なぜこの作りにしたか'],
	] },
	{ key: 'use', label: '動かしたい', who: 'smabo を使う人', steps: [
		['environment', '要る機器と版'], ['deployment', 'どこで何が動くか'], ['startup', '起動の順番'], ['screens', '画面の使い方'], ['robot-info', '走行・アーム・センサー'], ['llm', 'LLM と話す'],
	] },
	{ key: 'connect', label: 'プログラムをつなぎたい', who: '外部のプログラムを作る人', steps: [
		['communication', 'つなぎ先とプロトコル'], ['connect', 'つないでから流れ始めるまで'], ['routing', '誰に配られ、どの指令が通るか'], ['topics', 'トピックとメッセージの一覧'], ['external-programs', '作り方とテンプレート'], ['smabo-ros', '実例: smabo-ros'],
	] },
	{ key: 'fix', label: 'コンポーネントを直したい', who: 'smabo のコンポーネントを直す人', steps: [
		['components', 'コンポーネントの役割と境目'], ['app', 'smabo-app の中'], ['web', 'smabo-web の中'], ['mcu', 'マイコンの中'], ['testing', 'テストのしかた'], ['coding', '書き方の決まり'],
	] },
];

// ── languages ──
// English is the site's root (/architecture/design/…), Japanese is under /ja/. The navigation
// above is written in Japanese; tr() gives its English.
export type Lang = 'en' | 'ja';
/** The language of a page, from its path. */
export const langOf = (url: URL | string): Lang => /^\/ja(\/|$)/.test(typeof url === 'string' ? url : url.pathname) ? 'ja' : 'en';
/** The path without its locale prefix. */
export const bare = (path: string) => path.replace(/^\/ja(?=\/|$)/, '');
/** The design page's slug ('' for the first page) from a path or URL. */
export const slugOf = (url: URL | string) => bare(typeof url === 'string' ? url : url.pathname).slice(BASE.length).replace(/\/$/, '');
/** A design page's address in a language. */
export const hrefIn = (slug: string, lang: Lang) => (lang === 'ja' ? '/ja' : '') + href(slug);
const EN: Record<string, string> = {
	// sections
	'知る': 'Know', '何のためにあり、どんなコンポーネントでできているか': 'What smabo is for, and what it is made of',
	'しくみ': 'How it works', 'コンポーネントどうしの約束と、機能の動き方': 'What the components agree on, and how the features work',
	'中身': 'Inside', '1 つのコンポーネントの中だけで変えられる作り': 'What can change inside one component alone',
	'資料': 'Reference', '決まり・図集・判断の記録': 'Rules, diagrams and the record of decisions',
	// chapters
	'1. はじめに': '1. Introduction', '2. 要件': '2. Requirements', '3. 全体の構成': '3. Overall structure', '4. 通信': '4. Communication',
	'5. セキュリティー': '5. Security', '6. 機能': '6. Features', '7. 画面': '7. Screens', '8. 外部のプログラム': '8. External programs',
	'9. コンポーネントの中': '9. Inside the components', '10. マイコンの中': '10. Inside the microcontroller', '11. ハードウェア': '11. Hardware',
	'12. 開発の決まり': '12. Development rules', '13. シーケンス図集': '13. Sequence diagrams', '14. 判断と課題': '14. Decisions and issues', '15. その他': '15. Other',
	// pages
	'はじめに': 'Introduction', '概要': 'Overview', 'ユースケース': 'Use cases', '機能要件': 'Functional requirements', '非機能要件': 'Non-functional requirements',
	'環境要件': 'Environment requirements', '規格との関係': 'Standards', 'コンポーネントの役割': 'Component roles', '動かす場所の構成': 'Deployment',
	'システム起動構成': 'System startup', '通信のしくみ': 'How communication works', 'つなぐときの流れ': 'Connecting', '振り分けと操作権': 'Routing and control',
	'設定の中継': 'Config relay', 'トピックとメッセージ': 'Topics and messages', 'セキュリティー': 'Security', '関節・走行・センサー': 'Joints, driving and sensors',
	'画像処理': 'Image processing', '音声': 'Speech', 'LLMとMCP': 'LLM and MCP', '画面仕様': 'Screens', '外部のプログラムの作り方': 'Writing external programs',
	'構成': 'Structure', '動き': 'Behavior', '通信': 'Communication', '設定': 'Configuration', 'ハードウェア': 'Hardware', '設計ファイル': 'Design files',
	'部品表': 'Bill of materials', '3Dプリントの部品': '3D-printed parts', '部品ごとの説明': 'Part by part', '寸法とはめあい': 'Dimensions and fits',
	'材料と印刷': 'Materials and printing', '組み立てと確かめ方': 'Assembly and checks', 'テスト方針': 'Testing policy', 'コーディング規約': 'Coding conventions',
	'構成とデザインパターン': 'Structure and design patterns', '静的解析': 'Static analysis', 'ガイドの流れ（一覧）': 'Guide flows (list)',
	'ガイド: 基礎': 'Guide: Basics', 'ガイド: 変形': 'Guide: Transform', 'ガイド: 機能拡張': 'Guide: Extensions', '攻撃ごとの流れ': 'Attack flows',
	'設計の判断': 'Design decisions', '技術選定': 'Technology choices', '制限と残っている課題': 'Limits and open issues', '設計の考え方': 'Design principles',
	'この設計書の作り方': 'How this document is made', 'このサイトのしくみ': 'How this site works', 'smabo-rosの調整': 'Tuning smabo-ros',
	'付録：アルゴリズムと計算式': 'Appendix: algorithms and formulas',
	// the map
	'操作と設定の画面': 'Control and settings screen', '外の AI アプリ': 'Outside AI apps', 'MCP でつなぐ': 'Connected over MCP',
	'サーバー・顔・センサー': 'Server, face, sensors', 'モーター・サーボ': 'Motors, servos', '実機の代わり': 'Stands in for the robot',
	'外部のプログラム': 'External programs', '例: smabo-ros': 'e.g. smabo-ros', 'LLM のサービス': 'LLM services', 'クラウドか PC': 'Cloud or PC',
	// reading paths
	'smabo を知りたい': 'Get to know smabo', '初めて読む人': 'Reading for the first time', '誰が何に使うか': 'Who uses it, for what',
	'どんなコンポーネントでできているか': 'What components it is made of', 'コンポーネントがどうつながるか': 'How the components connect',
	'どんな画面があるか': 'What screens there are', 'なぜこの作りにしたか': 'Why it is built this way',
	'動かしたい': 'Run it', 'smabo を使う人': 'Using smabo', '要る機器と版': 'Devices and versions needed', 'どこで何が動くか': 'What runs where',
	'起動の順番': 'Startup order', '画面の使い方': 'Using the screens', '走行・アーム・センサー': 'Driving, arm, sensors', 'LLM と話す': 'Talking to an LLM',
	'プログラムをつなぎたい': 'Connect a program', '外部のプログラムを作る人': 'Writing an external program', 'つなぎ先とプロトコル': 'Where to connect, and the protocol',
	'つないでから流れ始めるまで': 'From connecting to data flowing', '誰に配られ、どの指令が通るか': 'Who gets what, and which commands pass',
	'トピックとメッセージの一覧': 'Topics and messages', '作り方とテンプレート': 'How to write one, and the template', '実例: smabo-ros': 'Example: smabo-ros',
	'コンポーネントを直したい': 'Change a component', 'smabo のコンポーネントを直す人': 'Changing smabo\'s components', 'コンポーネントの役割と境目': 'Component roles and boundaries',
	'smabo-app の中': 'Inside smabo-app', 'smabo-web の中': 'Inside smabo-web', 'マイコンの中': 'Inside the microcontroller', 'テストのしかた': 'How to test',
	'書き方の決まり': 'Coding rules',
	// page furniture
	'smabo 全体': 'All of smabo', '関わるコンポーネント': 'Components', '関わる機能': 'Features', 'メインメニューを表示': 'Show the main menu',
	'メインメニュー': 'Main menu', 'メインメニューを隠す': 'Hide the main menu', '非表示': 'Hide', '設計書の区分': 'Sections of the design document',
	'目次': 'Contents', '前後のページ': 'Previous and next pages', '前のページ': 'Previous page', '読む目的': 'Why you are reading', '読む順': 'Reading order',
	'ページ': 'pages', 'smabo 全体の話': 'About all of smabo', 'この話の場所': 'Where this page is',
	'smabo のコンポーネントの地図': 'Map of smabo\'s components',
	'押すと、そのコンポーネントのページへ移ります。点線は、使うときだけ足すもの。': 'Click a component to open its page. Dashed ones are added only when used.',
	'サーバー': 'Server', 'あなたのプログラム': 'Your program',
	'初めて読む人。誰が何に使い、どんなコンポーネントでできているか': 'Reading for the first time: who uses smabo for what, and what components it is made of',
	'smabo-app・smabo-web・ESP32 の中と、テストと書き方の決まり': 'Inside smabo-app, smabo-web and the ESP32, and the rules for testing and coding',
};
/** The text in a language (the navigation is written in Japanese). */
export const tr = (ja: string, lang: Lang) => (lang === 'en' ? EN[ja] ?? ja : ja);
