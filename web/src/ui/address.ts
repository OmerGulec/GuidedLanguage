/** Where the one page of a word or grammar point is (005). */
export function itemHref(id: string): string {
	return `/dictionary/${encodeURIComponent(id)}`;
}
