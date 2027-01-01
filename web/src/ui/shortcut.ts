interface When {
	/** Whether it goes on while the key is held down. */
	repeats?: boolean;
	/** Whether also while something is typed in a field. */
	inField?: boolean;
}

// What a browser says of a key that a Japanese keyboard, still composing, takes for itself. Safari
// says only this of the Esc that ends it.
const COMPOSING = 229;

/** A handler for the window's key presses that calls `press` for one key. A press that did something
 * already does no more, since what it brought to the screen may listen for the same key. Enter on a
 * link or key reached with Tab is left to that link or key. */
export function shortcut(
	key: string,
	press: () => void,
	{ repeats = false, inField = false }: When = {}
): (event: KeyboardEvent) => void {
	return (event) => {
		const composing = event.isComposing || event.keyCode === COMPOSING;
		const typing = composing || (!inField && isField(event.target));
		const plain = !(event.ctrlKey || event.metaKey || event.altKey || (event.repeat && !repeats));
		const onAnother =
			event.key === 'Enter' &&
			event.target instanceof HTMLElement &&
			event.target.matches('a:focus-visible, button:focus-visible');
		if (event.key !== key || event.defaultPrevented || !plain || typing || onAnother) return;

		event.preventDefault();
		press();
	};
}

/** Whether what is pressed there is typed. A box to tick takes no letters. */
function isField(target: EventTarget | null): boolean {
	if (target instanceof HTMLInputElement) return !['checkbox', 'radio'].includes(target.type);
	return target instanceof HTMLTextAreaElement;
}

const NAMES: Record<string, string> = { ' ': 'space', Enter: 'enter', Escape: 'esc' };

export function keyName(key: string): string {
	return NAMES[key] ?? key;
}
