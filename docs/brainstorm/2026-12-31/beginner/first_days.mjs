// The beginner's day N on the compiled app: what each step shows, answered as somebody who knows what they were taught.
import { start, nameOf } from './page.mjs';
import { step, turn, mark, say, has } from './walk.mjs';
const only = process.env.ONLY; const port = +process.argv[2], dayN = +process.argv[3], full = process.argv[4] === 'full';
process.env.EMAIL = `day${dayN}@example.com`;
const p = await start(port, { phone: true });
const kana = /[\u4e00-\u9fff々]/;
/** A sentence with its printed readings in brackets, and what in it the learner has not met. */
function shown(v) {
	if (!v) return '(no sentence)';
	let out = '', at = 0;
	for (const r of [...v.ruby].sort((a, b) => a.start - b.start)) { out += v.text.slice(at, r.end) + `[${r.kana}]`; at = r.end; }
	out += v.text.slice(at);
	const un = v.spans.filter((s) => s.status === 'unknown').map((s) => v.text.slice(s.start, s.end) + (s.role === 'grammar' ? '*' : ''));
	return `${out} = ${v.translation ?? '(no English)'}${un.length ? `   <not met: ${un.join('、')}>` : ''}`;
}
console.log(`===== day ${dayN}`); await p.settle(200); console.log('TODAY:', say(p).slice(0, 700));
let n = 0, first = {};
for (const part of ['lessons', 'reviews', 'new']) {
	await p.go('/' + part); console.log(`-- ${part}`);
	for (; n < 400; n++) {
		const s = step(p);
		if (!s || (s.kind === 'done')) break;
		const i = s.item, word = i?.kind === 'word' ? `${s.spelling} [${i.readings[0]}] ${i.meaning.join(', ')}` : `${i?.name?.text ?? JSON.stringify(i?.name)} (${i?.written?.text ?? ''})`;
		const key = s.kind + (s.rung ?? s.reason ?? '') + (i?.kind ?? '');
		if (full || !first[key]) { first[key] = 1; console.log('   SCREEN', say(p).slice(0, s.kind === 'page' ? 1500 : 500)); }
		if (s.kind === 'card') {
			console.log(` ? ${s.rung} ${word} | ${s.rung === 'recognize' ? s.picks.map((k) => [k.right, ...k.wrong.map((w) => w.text)].join(' / ')).join(' || ') : ''} ${shown(s.passage)}`);
			if (s.types === null && !s.picks.length) await p.press('Show');
			else await turn(p, true);
			await mark(p, true);
		} else {
			console.log(` + ${s.kind} ${word} | ${s.kind === 'meeting' ? shown(s.passage) : s.examples.map((e) => shown(e.passage)).join(' ## ')}`);
			await p.press('Continue');
		}
	}
}
await p.go('/library'); await p.settle(300);
console.log('-- library'); console.log(say(p).slice(0, full ? 2500 : 1200));
for (let k = 0; k < 12; k++) {
	const offers = p.log.filter((l) => l.url.startsWith('/api/reader/next')); const got = JSON.parse(offers.at(-1).body), o = got.offer ?? got;
	if (o.kind === 'text') { const t = o.text; console.log(` TEXT ${t.source.name} ${t.register} lines ${o.stretch.first}-${o.stretch.last} of ${t.lines.length}`); for (const l of t.lines.slice(o.stretch.first, o.stretch.last + 1)) console.log(`   ${l.speaker}: ${shown(l)}`); }
	else if (o.kind === 'sentence') console.log(' SENTENCE', shown(o.passage)); else { console.log(' ', JSON.stringify(o).slice(0, 200)); break; }
	if (!has(p, 'Done')) { console.log('keys', p.keys().slice(-6)); break; }
	const before = offers.length; await p.press('Done'); await p.settle(200);
	// Its questions stand beside the text once it is read. The first option is taken.
	for (const question of o.questions?.questions ?? []) {
		console.log(` QUESTION ${question.prompt} ${question.options.join(' / ')}`);
		await p.click(p.doc.querySelector('main input[type=radio]')); await p.settle(200);
		await p.press(has(p, 'Next chat') ? 'Next chat' : 'Next question'); await p.settle(200);
	}
	const left = (await p.api('/api/today')).reading; if (left === 0) { console.log(' reading done after', k + 1); break; }
	if (p.log.filter((l) => l.url.startsWith('/api/reader/next')).length === before) { const key = ['Next', 'Continue', 'Another'].find((x) => has(p, x)); if (key) await p.press(key); else { console.log('keys', p.keys().slice(-6), say(p).slice(-200)); break; } }
}
await p.go('/'); console.log('END:', say(p).slice(0, 500)); console.log('errors', p.errors.slice(0, 3)); process.exit(0);
