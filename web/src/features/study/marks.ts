import type { Passage } from '../../api/client';

/** Where an item stands in a passage. */
export function marks(passage: Passage, item: string): { start: number; end: number }[] {
	return passage.spans.filter((span) => span.items.includes(item));
}
