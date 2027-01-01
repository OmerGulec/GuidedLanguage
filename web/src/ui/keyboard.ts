/** For a field: takes what is typed as its screen opens, where there is a keyboard. On a phone it
 * would bring one up, over the screen nobody has read yet. */
export function typedFirst(field: HTMLElement): void {
	if (matchMedia('(hover: hover)').matches) field.focus({ preventScroll: true });
}
