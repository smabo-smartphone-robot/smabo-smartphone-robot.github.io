// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';
import partytown from '@astrojs/partytown';
import remarkFigrefs from './src/plugins/remark-figrefs.mjs';

// smabo site on Starlight. English is the root locale (/, /guides/…),
// Japanese lives under /ja/ (/ja/, /ja/guides/…).
export default defineConfig({
	site: 'https://smabo-smartphone-robot.github.io',
	// Text exactly as written: no automatic curly quotes or dashes.
	// Design pages: numbered figures and tables, referred to as @fig-… / @tbl-… (src/plugins/remark-figrefs.mjs).
	markdown: { smartypants: false, remarkPlugins: [remarkFigrefs] },
	integrations: [
		// Runs third-party scripts marked type="text/partytown" (e.g. analytics)
		// in a web worker so they don't slow the page. dataLayer.push is
		// forwarded for Google Analytics (gtag).
		partytown({ config: { forward: ['dataLayer.push'] } }),
		starlight({
			title: 'smabo',
			// Fail the build on broken links between pages and to headings.
			// While the design document is being translated, links into it from English pages are not checked
			// (its pages not yet in English are shown from Japanese). Remove the exclude when it is done.
			plugins: [starlightLinksValidator({ exclude: ['/architecture/design/', '/architecture/design/**'] })],
			// The design document's own sidebar.
			routeMiddleware: './src/designSidebar.ts',
			favicon: '/favicon.ico',
			// Page title with the guide's one-line summary under it.
			components: {
				PageTitle: './src/components/PageTitle.astro',
				Pagination: './src/components/Pagination.astro',
				// A chapter's overview page ends with the cards of the chapter's pages.
				MarkdownContent: './src/components/MarkdownContent.astro',
				Sidebar: './src/components/Sidebar.astro',
				PageSidebar: './src/components/PageSidebar.astro',
				// Keeps the language switch and GitHub link in the header on phones too.
				Header: './src/components/Header.astro',
			},
			// Code blocks as plain frames (no terminal-window title added).
			expressiveCode: { defaultProps: { frame: 'code' } },
			logo: { src: './src/assets/smabo-icon.png', alt: 'smabo' },
			// Pages not yet in English (the design document) are shown from Japanese.
			defaultLocale: 'ja',
			locales: {
				root: { label: 'English', lang: 'en' },
				ja: { label: '日本語', lang: 'ja' },
			},
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/smabo-smartphone-robot' },
			],
			customCss: [
				'./src/styles/smabo.css',
				'./src/styles/roadmap.css',
				'./src/styles/sysmap.css',
				'./src/styles/design.css',
				'./src/styles/design-ui.css',
				'./src/styles/look.css',
			],
			head: [
				// Google Search Console ownership (carried over from the old site)
				{ tag: 'meta', attrs: { name: 'google-site-verification', content: 'LUX9NyWTg4WhdFdIDHpMdgfZo5dcw49qeZiwvSGfwuY' } },
				{ tag: 'link', attrs: { rel: 'icon', type: 'image/png', href: '/images/smabo-icon.png' } },
				{ tag: 'link', attrs: { rel: 'preconnect', href: 'https://fonts.googleapis.com' } },
				{ tag: 'link', attrs: { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: true } },
				{
					tag: 'link',
					attrs: {
						rel: 'stylesheet',
						href: 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&family=IBM+Plex+Mono:wght@400;600&display=swap',
					},
				},
				{
					tag: 'link',
					attrs: {
						rel: 'stylesheet',
						href: 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css',
					},
				},
				// Roadmap and system diagrams.
				{ tag: 'script', attrs: { src: '/js/roadmap.js', defer: true } },
				{ tag: 'script', attrs: { src: '/js/sysmap.js', defer: true } },
				// 起動手順 popup and the top page's scroll reveal.
				{ tag: 'script', attrs: { src: '/js/site.js', defer: true } },
				{ tag: 'script', attrs: { src: '/js/design-ui.js', defer: true } },
				// Top page: the introduction video, scene by scene (swipe or dots).
				{ tag: 'script', attrs: { src: '/js/hero-slides.js', defer: true } },
			],
			// Grouped and ordered like the roadmap (roadmap.js). The design doc
			// (/architecture/design/) is reached by URL only, and so is
			// the LLM guide (/guides/llm/) for now.
			sidebar: [
				{ label: 'Getting Started', translations: { ja: 'はじめに' }, slug: 'guides/getting-started', attrs: { class: 'sb-ico sb-ico--route' } },
				{
					label: 'Basics (phone only)',
					translations: { ja: '基礎（スマホだけ）' },
					items: [
						{ label: "smabo-app", translations: { ja: 'smabo-app' }, slug: 'guides/smabo-app', attrs: { class: 'sb-ico sb-ico--device-mobile' } },
						{ label: "smabo-web", translations: { ja: 'smabo-web' }, slug: 'guides/smabo-web', attrs: { class: 'sb-ico sb-ico--device-desktop' } },
						{ label: "smabo's Face", translations: { ja: 'smaboの顔' }, slug: 'guides/smabo_face', attrs: { class: 'sb-ico sb-ico--mood-smile' } },
						{ label: "Phone Sensors", translations: { ja: 'スマホセンサ' }, slug: 'guides/smabo_sensors', attrs: { class: 'sb-ico sb-ico--device-mobile-vibration' } },
						{ label: "Audio Processing", translations: { ja: '音声処理' }, slug: 'guides/audioproc', attrs: { class: 'sb-ico sb-ico--microphone' } },
						{ label: "Image Processing", translations: { ja: '画像処理' }, slug: 'guides/imgproc', attrs: { class: 'sb-ico sb-ico--eye' } },
						{ label: "Base Parts", translations: { ja: 'ベースパーツの作成' }, slug: 'guides/base', attrs: { class: 'sb-ico sb-ico--puzzle' } },
					],
				},
				{
					label: 'Transform (phone + microcontroller)',
					translations: { ja: '変形（スマホ+マイコン）' },
					items: [
						{ label: "smabo-mcu", translations: { ja: 'smabo-mcu' }, slug: 'guides/smabo-mcu', attrs: { class: 'sb-ico sb-ico--cpu' } },
						{ label: "Hand", translations: { ja: 'ハンド' }, slug: 'guides/hand', attrs: { class: 'sb-ico sb-ico--hand-grab' } },
						{ label: "Head Rotation", translations: { ja: '首振り' }, slug: 'guides/neck', attrs: { class: 'sb-ico sb-ico--rotate-360' } },
						{ label: "Mobile Robot", translations: { ja: '移動ロボット' }, slug: 'guides/mobile', attrs: { class: 'sb-ico sb-ico--car' } },
						{ label: "Robot Arm", translations: { ja: 'ロボットアーム' }, slug: 'guides/arm', attrs: { class: 'sb-ico sb-ico--robot-arm' } },
						{ label: "w/ Encoder", translations: { ja: 'エンコーダ付' }, slug: 'guides/encmobile', attrs: { class: 'sb-ico sb-ico--gauge' } },
					],
				},
				{
					label: 'Extensions (phone + microcontroller + PC/SBC)',
					translations: { ja: '機能拡張（スマホ+マイコン+PC/SBC）' },
					items: [
						{ label: "smabo-ros", translations: { ja: 'smabo-ros' }, slug: 'guides/smabo-ros', attrs: { class: 'sb-ico sb-ico--pc-smabo' } },
						{ label: "Navigation", translations: { ja: 'ナビゲーション' }, slug: 'guides/nav', attrs: { class: 'sb-ico sb-ico--map-2' } },
						{ label: "Motion Planning", translations: { ja: '動作計画' }, slug: 'guides/plan', attrs: { class: 'sb-ico sb-ico--route' } },
					],
				},
			],
		}),
	],
});
