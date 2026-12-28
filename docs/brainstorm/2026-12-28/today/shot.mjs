// Pages to pictures, in a real browser and with nothing installed: node shot.mjs JOBS CHROMIUM.
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const ud = mkdtempSync(join(tmpdir(), 'draw-'));
const chrome = spawn(process.argv[3], ['--headless', '--no-sandbox', '--no-zygote', '--in-process-gpu', '--disable-gpu', '--disable-dev-shm-usage', '--no-proxy-server', '--hide-scrollbars', '--font-render-hinting=none', `--user-data-dir=${ud}`, '--remote-debugging-port=0', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const url = await new Promise((ok, no) => {
	let said = '';
	chrome.stderr.on('data', (d) => { said += d; const m = said.match(/ws:\/\/\S+/); if (m) ok(m[0]); });
	setTimeout(() => no(new Error('no devtools: ' + said)), 15000).unref();
});
const ws = new WebSocket(url);
await new Promise((ok) => (ws.onopen = ok));
let id = 0; const waiting = new Map(); const events = [];
ws.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.id) { waiting.get(m.id)(m); waiting.delete(m.id); } else events.forEach((f) => f(m)); };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { const n = ++id; waiting.set(n, (m) => (m.error ? no(new Error(method + ': ' + m.error.message)) : ok(m.result))); ws.send(JSON.stringify({ id: n, method, params, sessionId })); setTimeout(() => waiting.has(n) && no(new Error(method + ' timed out')), 20000).unref(); });
try {
	const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
	const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
	const on = (m, p) => send(m, p, sessionId);
	await on('Page.enable');
	for (const job of jobs) {
		await on('Emulation.setDeviceMetricsOverride', { width: job.width, height: job.height, deviceScaleFactor: 2, mobile: !!job.phone });
		await on('Emulation.setEmulatedMedia', { features: [{ name: 'hover', value: job.phone ? 'none' : 'hover' }] });
		const loaded = new Promise((ok) => events.push((m) => m.method === 'Page.loadEventFired' && ok()));
		await on('Page.navigate', { url: 'file://' + job.html });
		await loaded; events.length = 0;
		await on('Runtime.evaluate', { expression: 'document.fonts.ready.then(() => 1)', awaitPromise: true });
		if (job.run) await on('Runtime.evaluate', { expression: job.run, awaitPromise: true });
		const { data } = await on('Page.captureScreenshot', { format: 'png' });
		writeFileSync(job.png, Buffer.from(data, 'base64'));
		if (job.ask) console.log(job.png.split('/').pop(), JSON.stringify((await on('Runtime.evaluate', { expression: job.ask, returnByValue: true })).result.value));
	}
} finally { chrome.kill(); ws.close(); }
