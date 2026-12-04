/** Parts of a text marked by where they start and end. */
export interface Span {
	start: number;
	end: number;
}

export interface Piece<S extends Span> {
	text: string;
	start: number;
	end: number;
	/** The span this piece is, or null between spans. */
	span: S | null;
}

/** A text cut into the given spans and the text between them. A span that overlaps one before
 * it is left out. */
export function cut<S extends Span>(text: string, spans: S[]): Piece<S>[] {
	const pieces: Piece<S>[] = [];
	let reached = 0;
	for (const span of [...spans].sort((a, b) => a.start - b.start)) {
		if (span.start < reached) continue;
		if (span.start > reached) pieces.push(between(text, reached, span.start));
		pieces.push({ text: text.slice(span.start, span.end), start: span.start, end: span.end, span });
		reached = span.end;
	}
	if (reached < text.length) pieces.push(between(text, reached, text.length));
	return pieces;
}

/** The spans inside part of a text, measured from where that part starts. */
export function within<S extends Span>(spans: S[], start: number, end: number): S[] {
	return spans
		.filter((span) => start <= span.start && span.end <= end)
		.map((span) => ({ ...span, start: span.start - start, end: span.end - start }));
}

function between<S extends Span>(text: string, start: number, end: number): Piece<S> {
	return { text: text.slice(start, end), start, end, span: null };
}
