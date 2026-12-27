// Draws the Dictionary's components to HTML from made-up answers, as ../screens/render.mjs draws
// the app's own screens: node render.mjs FOLDER, from this folder with web/node_modules linked in it.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';

const WEB = fileURLToPath(new URL('../../../../web', import.meta.url));
const HERE = fileURLToPath(new URL('.', import.meta.url)).replace(/\/$/, '');
const OUT = process.argv[2];
const uncovered = 'let uncovered = $state<string[]>([]);';
const begun = {
	name: 'begun',
	enforce: 'pre',
	transform(code, id) {
		if (!id.endsWith('Entries.svelte')) return;
		if (!code.includes(uncovered)) throw new Error('Entries.svelte has changed');
		return { code: code.replace(uncovered, 'let uncovered = $state<string[]>(globalThis.screen.uncovered ?? []);'), map: null };
	}
};
const stubs = {
	name: 'stubs',
	enforce: 'pre',
	resolveId: (id) => (id.startsWith('$app/') ? `\0${id}` : undefined),
	load(id) {
		if (id === '\0$app/navigation') return 'export const goto = () => {};';
		if (id === '\0$app/state') return 'export const page = { url: new URL("http://x/dictionary") };';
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
for (const screen of JSON.parse(readFileSync(`${OUT}/screens.json`, 'utf8'))) {
	globalThis.screen = screen;
	const { head, body } = render(Screen, { props: screen });
	writeFileSync(`${OUT}/${screen.name}.html`, `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>${tokens}</style>${head}</head><body>${body}</body></html>`);
}
await vite.close();
process.exit(0);
