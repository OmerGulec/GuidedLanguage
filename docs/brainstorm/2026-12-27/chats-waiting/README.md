# Chats translated and waiting for review

Batches 5001 to 5006: 86 chats, 2,736 lines, the easiest of those without English. They were translated on 27 December 2026 and passed `check`. Nobody has reviewed them, so their English is not in `content/`.

They were cut in the cloud, so they hold chats that also stand in the first batches from 1421 on the stick. Review these before translating any chat, or the same chats are translated twice.

1. Copy the `.txt` and `.tsv` files from here into `data/translating/`.
2. From `server/`: `uv run python -m pipeline.translating check 5001 5002 5003 5004 5005 5006`. It lays out what the reviewers read.
3. Two reviewers, three batches each: step 3 of the prompt in `docs/translations.md`, with `instructions.md` in place of `fiction.md` and no lines on fiction.
4. `keep 5001 5002 5003 5004 5005 5006`, then commit and delete this folder.
5. `cut rpc mpc`. It cuts the chats not begun anew, without these 86, and numbers them from 5007.
