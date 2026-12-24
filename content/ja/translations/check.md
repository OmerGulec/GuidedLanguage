# Checking the translations

Above are the instructions the English was written to. Below are texts already translated. Each starts with a line `=== name ===`, then a `#` line on who the speakers are, then its lines: `number<TAB>speaker<TAB>Japanese<TAB>English`.

Check the English against the Japanese. Read each whole text before judging any of its lines. Report what would mislead a learner or fall short of the instructions:

- person: the wrong person does or is something (who does what to whom, "I" for "we", one child become several).
- meaning: a wrong meaning, tense or negation; a question read as a statement.
- addition: something the Japanese does not say, or something it says left out.
- name: a name made up, changed or translated.
- register: polite strangers made casual, or the reverse.
- alignment: English that belongs to another line.
- stiff: English so literal or unnatural that it would mislead.

Mark each fault `error` when a learner would understand the Japanese wrongly from it, `minor` when they would understand it rightly but the English should be better. Where the English is a fair reading, leave it: no matters of taste.

Output one line per fault, tab-separated: the text's name, the line's own number in the text (the first thing on the line, not its place in the file), the kind, error or minor, the English as it should be, a reason in a few words. Then a last line: `checked<TAB>` and the number of lines you read. Nothing else: no preamble, no code fences.
