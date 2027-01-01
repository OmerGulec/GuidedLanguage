/** Whether the server still has to answer after something asked of it failed. */
class Answering {
	failed = $state(false);
	#asked = 0;
	#failedAt = 0;

	/** The number of something about to be asked. */
	ask(): number {
		this.#asked += 1;
		return this.#asked;
	}

	/** Only what was asked since the failure says that the server answers again. */
	answered(number: number): void {
		if (number > this.#failedAt) this.failed = false;
	}

	fail(): void {
		this.failed = true;
		this.#failedAt = this.#asked;
	}
}

export const server = new Answering();
