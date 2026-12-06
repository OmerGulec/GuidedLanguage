import type { Passage, Span } from '../../api/client';

/**
 * The one item a span's entry shows, which a look-up or a miss is about; none when it lists
 * several uses of a form, since which one is meant is not known (013).
 */
export function shownItem(passage: Passage, span: Span): string | null {
	const shown = span.items.filter((item) => passage.items[item] !== undefined);
	return shown.length === 1 ? (shown[0] ?? null) : null;
}
