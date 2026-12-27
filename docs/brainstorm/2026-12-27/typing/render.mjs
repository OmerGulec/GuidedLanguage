// Draws the typing screens to HTML from the server's answers, as ../screens/render.mjs draws others:
// node render.mjs FOLDER, from this folder with web/node_modules linked in it.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

const WEB = fileURLToPath(new URL('../../../../web', import.meta.url));
const OUT = process.argv[2];
const HERE = fileURLToPath(new URL('.', import.meta.url)).replace(/\/$/, '');
const begins = {
	'Study.svelte': [
		['let next = $state<Next | null>(null);', 'let next = $state<Next | null>(globalThis.screen.next);'],
		['let shown = $state(false);', 'let shown = $state(globalThis.screen.over);'],
		['let answered = $state(0);', 'let answered = $state(globalThis.screen.answered);'],
		[
			'let typing = $state.raw<Typing | null>(null);',
			`const begun = new Typing('');
			begun.tries = globalThis.screen.tries;
			begun.judged = globalThis.screen.judged;
			let typing = $state.raw<Typing | null>(begun);`
		]
	]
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
		if (id === '\0$app/navigation') return 'export const goto = () => {}; export const afterNavigate = () => {};';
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
const { finished } = await vite.ssrLoadModule(`${WEB}/src/langs/ja/kana.ts`);
const tokens = readFileSync(`${WEB}/src/ui/tokens.css`, 'utf8').replaceAll("url('/fonts/", `url('file://${WEB}/static/fonts/`);
for (const screen of JSON.parse(readFileSync(`${OUT}/screens.json`, 'utf8'))) {
	const { tries, judged } = screen;
	globalThis.screen = {
		...screen,
		// As they stand in the field: Latin letters are kana by then.
		tries: tries.map(finished),
		over: judged?.kind === 'right' || tries.length === 2,
		path: '/reviews'
	};
	const { head, body } = render(Screen);
	// The renderer does not wrap what is said of an answer as a browser does.
	const wraps = '[role=status] p { flex: 1 1 0 }';
	writeFileSync(`${OUT}/${screen.name}.html`, `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>${tokens}</style>${head}<style>${wraps}</style></head><body>${body}</body></html>`);
}
await vite.close();
process.exit(0);
