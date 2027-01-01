import type { GrammarEntry, Span, Word } from '../../api/client';

export type Items = Record<string, Word | GrammarEntry>;

/**
 * The one item a span's entry shows, which a look-up or a miss is about; none when it lists
 * several uses of a form, since which one is meant is not known (013).
 */
export function shownItem(items: Items, span: Span): string | null {
	const shown = span.items.filter((item) => items[item] !== undefined);
	return shown.length === 1 ? (shown[0] ?? null) : null;
}
