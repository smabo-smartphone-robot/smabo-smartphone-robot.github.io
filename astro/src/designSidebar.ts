// The design document (/architecture/design/…) has its own sidebar. It is reached
// by URL only: the guides' sidebar (astro.config.mjs) does not list it.
import { defineRouteMiddleware, type StarlightRouteData } from '@astrojs/starlight/route-data';
import { langOf, tr } from './designNav';

const BASE = '/architecture/design/';

/** The path without its locale, ending in a slash. */
const bare = (url: URL) => url.pathname.replace(/^\/ja(?=\/)/, '').replace(/\/?$/, '/');
export const isDesignPage = (url: URL) => bare(url).startsWith(BASE);

const PAGES: [string, [string, string][]][] = [
	['1. はじめに', [['', 'はじめに']]],
	['2. 要件', [['requirements-overview', '概要'], ['usecases', 'ユースケース'], ['functional', '機能要件'], ['non-functional', '非機能要件'], ['environment', '環境要件'], ['standards', '規格との関係']]],
	['3. 全体の構成', [['structure-overview', '概要'], ['components', 'コンポーネントの役割'], ['deployment', '動かす場所の構成'], ['startup', 'システム起動構成']]],
	['4. 通信', [['communication-overview', '概要'], ['communication', '通信のしくみ'], ['connect', 'つなぐときの流れ'], ['routing', '振り分けと操作権'], ['config-relay', '設定の中継'], ['topics', 'トピックとメッセージ']]],
	['5. セキュリティー', [['security-overview', '概要'], ['security', 'セキュリティー']]],
	['6. 機能', [['features-overview', '概要'], ['robot-info', '関節・走行・センサー'], ['vision', '画像処理'], ['speech', '音声'], ['llm', 'LLMとMCP']]],
	['7. 画面', [['screens-overview', '概要'], ['screens', '画面仕様']]],
	['8. 外部のプログラム', [['extension-overview', '概要'], ['external-programs', '外部のプログラムの作り方']]],
	['9. コンポーネントの中', [['inside-overview', '概要'], ['app', 'smabo-app'], ['web', 'smabo-web'], ['sim', 'smabo-sim'], ['smabo-ros', 'smabo-ros']]],
	['10. マイコンの中', [['mcu-overview', '概要'], ['mcu', '構成'], ['mcu-flows', '動き'], ['mcu-protocol', '通信'], ['mcu-config', '設定'], ['mcu-hardware', 'ハードウェア']]],
	['11. ハードウェア', [['hardware-overview', '概要'], ['hardware-files', '設計ファイル'], ['hardware-bom', '部品表'], ['parts', '3Dプリントの部品'], ['hardware-parts', '部品ごとの説明'], ['hardware-fit', '寸法とはめあい'], ['hardware-print', '材料と印刷'], ['hardware-verify', '組み立てと確かめ方']]],
	['12. 開発の決まり', [['development-overview', '概要'], ['testing', 'テスト方針'], ['coding', 'コーディング規約'], ['patterns', '構成とデザインパターン'], ['static-analysis', '静的解析']]],
	['13. シーケンス図集', [['flows-overview', '概要'], ['guide-flows', 'ガイドの流れ（一覧）'], ['guide-flows-basic', 'ガイド: 基礎'], ['guide-flows-transform', 'ガイド: 変形'], ['guide-flows-extension', 'ガイド: 機能拡張'], ['security-flows', '攻撃ごとの流れ']]],
	['14. 判断と課題', [['decisions-overview', '概要'], ['decisions', '設計の判断'], ['tech-choices', '技術選定'], ['limits', '制限と残っている課題']]],
	['15. その他', [['principles', '設計の考え方'], ['about-this-doc', 'この設計書の作り方'], ['site', 'このサイトのしくみ'], ['smabo-ros-tuning', 'smabo-rosの調整'], ['algorithms', '付録：アルゴリズムと計算式']]],
];

type Entry = StarlightRouteData['sidebar'][number];
type Link = Extract<Entry, { type: 'link' }>;

export const onRequest = defineRouteMiddleware((context) => {
	if (!isDesignPage(context.url)) return;
	const here = bare(context.url);
	const lang = langOf(context.url);
	const pre = lang === 'ja' ? '/ja' : '';
	const route = context.locals.starlightRoute;
	const links: Link[] = [];
	route.sidebar = PAGES.map(([label, pages]): Entry => ({
		type: 'group',
		label: tr(label, lang),
		collapsed: false,
		badge: undefined,
		entries: pages.map(([slug, text]) => {
			const path = BASE + (slug ? `${slug}/` : '');
			const href = pre + path;
			const link: Link = { type: 'link', label: tr(text, lang), href, isCurrent: path === here, badge: undefined, attrs: {} };
			links.push(link);
			return link;
		}),
	}));
	const i = links.findIndex((l) => l.isCurrent);
	route.pagination = { prev: links[i - 1], next: links[i + 1] };
});
