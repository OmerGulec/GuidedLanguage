/** A handler for the window's key presses that calls `press` for one key, typed outside a field;
 * held down, only once unless it `repeats`. A press that did something already does no more, since
 * what it brought to the screen may listen for the same key. */
export function shortcut(
	key: string,
	press: () => void,
	repeats = false
): (event: KeyboardEvent) => void {
	return (event) => {
		const typing =
			event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement;
		const plain = !(event.ctrlKey || event.metaKey || event.altKey || (event.repeat && !repeats));
		if (event.key !== key || event.defaultPrevented || !plain || typing) return;

		event.preventDefault();
		press();
	};
}

const NAMES: Record<string, string> = { ' ': 'space', Enter: 'enter', Escape: 'esc' };

export function keyName(key: string): string {
	return NAMES[key] ?? key;
}
