import type { Passage, Word } from '../../api/client';

/** Where an item stands in a passage. */
export function marks(passage: Passage, item: string): { start: number; end: number }[] {
	return passage.spans.filter((span) => span.items.includes(item));
}

/** A word's readings, unless it is shown in the only one, where they would say it twice. */
export function readings(word: Word, shown: string | null): string {
	return word.readings.length === 1 && word.readings[0] === shown ? '' : word.readings.join('、');
}
