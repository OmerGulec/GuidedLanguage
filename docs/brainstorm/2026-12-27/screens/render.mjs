// Draws the app's own screens to HTML from the server's answers, for a machine with no browser to
// photograph them in: the components as they are, their first state taken from the answer in place
// of a request. From this folder, with web/node_modules linked in it:
//   answers.py PACK FOLDER (from server/, PYTHONPATH=.), node render.mjs FOLDER/screens.json,
//   then draw.py NAME... with WeasyPrint, and Noto Serif CJK for the Japanese.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

const WEB = fileURLToPath(new URL('../../../../web', import.meta.url));
const HERE = fileURLToPath(new URL('.', import.meta.url)).replace(/\/$/, '');
const begins = {
	'Study.svelte': [
		['let next = $state<Next | null>(null);', 'let next = $state<Next | null>(globalThis.screen.next);'],
		['let shown = $state(false);', 'let shown = $state(globalThis.screen.shown);'],
		['let answered = $state(0);', 'let answered = $state(globalThis.screen.answered);'],
		['let last = $state<string | null>(null);', 'let last = $state<string | null>(globalThis.screen.answered > 0 ? "x" : null);']
	],
	'Today.svelte': [['let day = $state<Today | null>(null);', 'let day = $state<Today | null>(globalThis.screen.today);']]
};
const begun = {
	name: 'begun',
	enforce: 'pre',
	transform(code, id) {
		const file = id.split('?')[0].split('/').pop();
		if (id.includes('?') || !(file in begins)) return;
		for (const [from, to] of begins[file]) {
			if (!code.includes(from)) throw new Error(`${file} no longer has ${from}`);
			code = code.replace(from, to);
		}
		return { code, map: null };
	}
};
const stubs = {
	name: 'stubs',
	enforce: 'pre',
	resolveId: (id) => (id.startsWith('$app/') ? `\0${id}` : undefined),
	load(id) {
		if (id === '\0$app/navigation') return 'export const goto = () => {};';
		if (id === '\0$app/state') return 'export const page = { get url() { return new URL("http://x" + globalThis.screen.path); } };';
	}
};
const vite = await createServer({
	root: WEB,
	configFile: false,
	logLevel: 'error',
	appType: 'custom',
	server: { middlewareMode: true, hmr: false, watch: null, fs: { strict: false } },
	optimizeDeps: { noDiscovery: true, include: [] },
	plugins: [begun, stubs, svelte({ configFile: false, compilerOptions: { css: 'injected', runes: true } })]
});
const { render } = await vite.ssrLoadModule('svelte/server');
const { default: Screen } = await vite.ssrLoadModule(`${HERE}/Screen.svelte`);
const tokens = readFileSync(`${WEB}/src/ui/tokens.css`, 'utf8').replaceAll("url('/fonts/", `url('file://${WEB}/static/fonts/`);
for (const screen of JSON.parse(readFileSync(process.argv[2], 'utf8'))) {
	globalThis.screen = { next: null, shown: false, answered: 0, today: null, ...screen };
	const { head, body } = render(Screen, { props: { part: screen.part } });
	writeFileSync(`${HERE}/${screen.name}.html`, `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>${tokens}</style>${head}</head><body>${body}</body></html>`);
	console.log(screen.name, body.length);
}
await vite.close();
process.exit(0);
