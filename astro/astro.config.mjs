// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';
import partytown from '@astrojs/partytown';
import remarkFigrefs from './src/plugins/remark-figrefs.mjs';

// smabo site on Starlight. Japanese is the root locale (/, /guides/…),
// English lives under /en/ (/en/, /en/guides/…).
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
			plugins: [starlightLinksValidator()],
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
			defaultLocale: 'root',
			locales: {
				root: { label: '日本語', lang: 'ja' },
				en: { label: 'English', lang: 'en' },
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
				{ label: 'はじめに', translations: { en: 'Getting Started' }, slug: 'guides/getting-started', attrs: { class: 'sb-ico sb-ico--route' } },
				{
					label: '基礎（スマホだけ）',
					translations: { en: 'Basics (phone only)' },
					items: [
						{ label: 'smabo-app', translations: { en: "smabo-app" }, slug: 'guides/smabo-app', attrs: { class: 'sb-ico sb-ico--device-mobile' } },
						{ label: 'smabo-web', translations: { en: "smabo-web" }, slug: 'guides/smabo-web', attrs: { class: 'sb-ico sb-ico--device-desktop' } },
						{ label: 'smaboの顔', translations: { en: "smabo's Face" }, slug: 'guides/smabo_face', attrs: { class: 'sb-ico sb-ico--mood-smile' } },
						{ label: 'スマホセンサ', translations: { en: "Phone Sensors" }, slug: 'guides/smabo_sensors', attrs: { class: 'sb-ico sb-ico--device-mobile-vibration' } },
						{ label: '音声処理', translations: { en: "Audio Processing" }, slug: 'guides/audioproc', attrs: { class: 'sb-ico sb-ico--microphone' } },
						{ label: '画像処理', translations: { en: "Image Processing" }, slug: 'guides/imgproc', attrs: { class: 'sb-ico sb-ico--eye' } },
						{ label: 'ベースパーツの作成', translations: { en: "Base Parts" }, slug: 'guides/base', attrs: { class: 'sb-ico sb-ico--puzzle' } },
					],
				},
				{
					label: '変形（スマホ+マイコン）',
					translations: { en: 'Transform (phone + microcontroller)' },
					items: [
						{ label: 'smabo-mcu', translations: { en: "smabo-mcu" }, slug: 'guides/smabo-mcu', attrs: { class: 'sb-ico sb-ico--cpu' } },
						{ label: 'ハンド', translations: { en: "Hand" }, slug: 'guides/hand', attrs: { class: 'sb-ico sb-ico--hand-grab' } },
						{ label: '首振り', translations: { en: "Head Rotation" }, slug: 'guides/neck', attrs: { class: 'sb-ico sb-ico--rotate-360' } },
						{ label: '移動ロボット', translations: { en: "Mobile Robot" }, slug: 'guides/mobile', attrs: { class: 'sb-ico sb-ico--car' } },
						{ label: 'ロボットアーム', translations: { en: "Robot Arm" }, slug: 'guides/arm', attrs: { class: 'sb-ico sb-ico--robot-arm' } },
						{ label: 'エンコーダ付', translations: { en: "w/ Encoder" }, slug: 'guides/encmobile', attrs: { class: 'sb-ico sb-ico--gauge' } },
					],
				},
				{
					label: '機能拡張（スマホ+マイコン+PC/SBC）',
					translations: { en: 'Extensions (phone + microcontroller + PC/SBC)' },
					items: [
						{ label: 'smabo-ros', translations: { en: "smabo-ros" }, slug: 'guides/smabo-ros', attrs: { class: 'sb-ico sb-ico--pc-smabo' } },
						{ label: 'ナビゲーション', translations: { en: "Navigation" }, slug: 'guides/nav', attrs: { class: 'sb-ico sb-ico--map-2' } },
						{ label: '動作計画', translations: { en: "Motion Planning" }, slug: 'guides/plan', attrs: { class: 'sb-ico sb-ico--route' } },
					],
				},
			],
		}),
	],
});
