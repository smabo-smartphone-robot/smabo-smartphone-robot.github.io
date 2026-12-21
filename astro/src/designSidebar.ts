// The design document (/architecture/design/…) has its own sidebar. It is reached
// by URL only: the guides' sidebar (astro.config.mjs) does not list it.
import { defineRouteMiddleware, type StarlightRouteData } from '@astrojs/starlight/route-data';

const BASE = '/architecture/design/';

/** The path without its locale, ending in a slash. */
const bare = (url: URL) => url.pathname.replace(/^\/en(?=\/)/, '').replace(/\/?$/, '/');
export const isDesignPage = (url: URL) => bare(url).startsWith(BASE);

const PAGES: [string, [string, string][]][] = [
	['全体', [['', 'はじめに'], ['communication', '通信のしくみ'], ['topics', 'トピック一覧'], ['messages', 'メッセージの形'], ['deployment', '動かす場所の構成'], ['limits', '制限と残っている課題']]],
	['要件', [['usecases', 'ユースケース'], ['functional', '機能要件'], ['non-functional', '非機能要件'], ['environment', '環境要件と技術選定']]],
	['機能', [['robot-info', '関節・走行・センサー'], ['vision', '画像処理'], ['speech', '音声'], ['llm', 'LLM と MCP'], ['security', 'セキュリティ']]],
	['部品', [['components', '各部品の中身'], ['smabo-ros', 'smabo-ros'], ['smabo-ros-tuning', 'smabo-ros の調整'], ['external-programs', '外部のプログラムの作り方']]],
	['ESP32', [['esp32', '構成'], ['esp32-flows', '動き'], ['esp32-protocol', '通信'], ['esp32-config', '設定'], ['esp32-hardware', 'ハードウェア']]],
	['画面と起動', [['screens', '画面仕様'], ['startup', 'システム起動構成']]],
	['開発の決まり', [['testing', 'テスト方針'], ['coding', 'コーディング規約'], ['static-analysis', '静的解析']]],
	['シーケンス図集', [['guide-flows', 'ガイドの流れ（一覧）'], ['guide-flows-basic', 'ガイド: 基礎'], ['guide-flows-transform', 'ガイド: 変形'], ['guide-flows-extension', 'ガイド: 機能拡張'], ['security-flows', '攻撃ごとの流れ']]],
];

type Entry = StarlightRouteData['sidebar'][number];
type Link = Extract<Entry, { type: 'link' }>;

export const onRequest = defineRouteMiddleware((context) => {
	if (!isDesignPage(context.url)) return;
	const here = bare(context.url);
	const route = context.locals.starlightRoute;
	const links: Link[] = [];
	route.sidebar = PAGES.map(([label, pages]): Entry => ({
		type: 'group',
		label,
		collapsed: false,
		badge: undefined,
		entries: pages.map(([slug, text]) => {
			const href = BASE + (slug ? `${slug}/` : '');
			const link: Link = { type: 'link', label: text, href, isCurrent: href === here, badge: undefined, attrs: {} };
			links.push(link);
			return link;
		}),
	}));
	const i = links.findIndex((l) => l.isCurrent);
	route.pagination = { prev: links[i - 1], next: links[i + 1] };
});
