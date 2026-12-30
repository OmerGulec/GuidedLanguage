/** A sound of a reading with its small kana, as じょ is one: what the voice rises and drops on. */
const MORA = /.[ゃゅょぁぃぅぇぉャュョァィゥェォ]?/g;

interface Said {
	before: string;
	high: string;
	after: string;
	/** Whether the voice drops after what is said high, or stays up to the word's end. */
	drops: boolean;
}

/** A reading cut by how it is said in standard Japanese. The voice rises after the first mora,
 * or starts high and drops at once when the first is the last high one. */
export function high(reading: string, accent: number | null): Said {
	if (accent === null) return { before: reading, high: '', after: '', drops: false };

	const moras = reading.match(MORA) ?? [];
	const from = accent === 1 ? 0 : 1;
	const to = accent === 0 ? moras.length : accent;
	return {
		before: moras.slice(0, from).join(''),
		high: moras.slice(from, to).join(''),
		after: moras.slice(to).join(''),
		drops: accent !== 0
	};
}
