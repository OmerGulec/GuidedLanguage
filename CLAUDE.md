# Working on GuidedLanguage

It runs on the owner's Windows PC, in PowerShell; ignore the WSL rules in the owner's `workstation` repository, which are superseded.

Decisions live in `docs/decisions/`. Read the ones your change touches before writing code.
Where things stand, what is next and how we work: `docs/status.md`. Keep it current.

## Checks

Run from `server/` before every commit:

```
uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run lint-imports && uv run python -X warn_default_encoding -m pytest
```

## Code

- Code explains itself. Names say what a thing is in the domain. No names or comments that refer to a conversation, a task, a ticket or anything else the reader would have to look up.
- Comments are rare and say why, never what. Write them the way maintainers of a mature, respected codebase do. Avoid verbosity.
- Names are full words and short. One name per concept (see Glossary).
- Numbers that mean something get a name.
- Blank lines separate the logical steps of a function.
- Field names from external formats (JMdict tags, UniDic features) get domain names once, where they are read.
- Before adding to a function or file, ask whether the result is professionally acceptable. If it isn't, refactor first.
- No speculative abstraction. Interfaces exist only at the seams named in 011.
- No new dependency without the owner's approval.
- Python follows 003.

## Errors

- Expected outcomes are part of the return type: `X | None`, or a closed union of result types handled with an exhaustive `match`.
- Exceptions are for bugs and I/O failures. They are caught only at the edge of the shell (API handlers, pipeline steps), never inside `core/`.
- Web: expected outcomes are in the response type; network failures throw and are handled in one place.

## Tests

- A test must be able to fail for a plausible bug. Tests that restate the code or can't fail are not written.
- Behaviour, architecture and the running app are all tested (012).
- Learner states come from the simulator (012), never from hand-built rows.
- Never run paid commands: `eval`, pipeline model passes.

## Working

- One feature: one short spec, one folder.
- The owner approves what the learner meets: the path, the lessons, and each screen as recorded from the running app. The code, `core/` included, is ours to get right, held by tests and review.
- Don't change the dependency rules or `docs/decisions/` without the owner's approval.
- End each change with a short list of the decisions it made.
- Commits are small and say why.
- After pushing the session branch, fast-forward `main` to it. The owner's standing permission: never ask.

## Glossary

`docs/glossary.md`. Use its terms and no synonyms.
