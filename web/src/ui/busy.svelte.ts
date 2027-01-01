/** Whether something a key started is still under way, and the keys wait for it. They work again also
 * where the server did not answer, so that it can be asked again. */
export class Busy {
	now = $state(false);

	async during<T>(work: () => Promise<T>): Promise<T> {
		this.now = true;
		try {
			return await work();
		} finally {
			this.now = false;
		}
	}
}
