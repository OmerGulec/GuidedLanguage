import { snapshot } from '$app/navigation';

import { scrollDownTo, scrolled } from '../../ui/scrolling';

/** Keeps where a screen was left, so that Back returns to the same place in it. What it shows comes
 * from the server after it opens, and only once that is `shown` is there anything to scroll. */
export function keptPlace(id: string, shown: () => boolean): void {
	let top = $state(0);

	snapshot({
		id: `${id} place`,
		capture: scrolled,
		restore: (left) => (top = left),
		reset: () => (top = 0)
	});

	$effect(() => {
		if (top > 0 && shown()) {
			scrollDownTo(top);
			top = 0;
		}
	});
}

/** Which parts of a list the learner opened or closed, kept as its place is. */
export class KeptFolds {
	#turned = $state<Record<string, boolean>>({});

	constructor(id: string) {
		snapshot({
			id: `${id} folds`,
			capture: () => $state.snapshot(this.#turned),
			restore: (left) => (this.#turned = left),
			reset: () => (this.#turned = {})
		});
	}

	open(title: string, atFirst: boolean): boolean {
		return this.#turned[title] ?? atFirst;
	}

	turn(title: string, open: boolean): void {
		this.#turned[title] = open;
	}
}
