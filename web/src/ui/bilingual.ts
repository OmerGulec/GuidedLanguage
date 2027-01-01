import type { Span } from './spans';

export interface Part extends Span {
	text: string;
	japanese: boolean;
}

// With the marks that end or join what is said, which belong to the line before them.
const JAPANESE = /([\u2026\u3001-\u301f\u3041-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff01-\uff1f]+)/;

/** English with Japanese in it, in the parts of each. */
export function bilingual(text: string): Part[] {
	let start = 0;
	// Split at a captured pattern, every other part is what it matched.
	return text.split(JAPANESE).map((part, n) => {
		const found = { text: part, start, end: start + part.length, japanese: n % 2 === 1 };
		start = found.end;
		return found;
	});
}
