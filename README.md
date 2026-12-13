# GuidedLanguage

A Japanese study app: a Python server (FastAPI, fugashi) that also serves a Svelte web app, on
port 8000 of this PC, for the browser here and a phone on the same network. What it is for:
`docs/v1.md`. Where things stand and what is next: `docs/status.md`. How we work on it:
`CLAUDE.md`.

## How to run

In PowerShell, on Windows. First time, or after pulling changes:

```powershell
cd D:\Projects\GuidedLanguage\server
uv sync
uv run python -m pipeline.build
cd ..\web
npm ci
npm run api
npm run build
```

`pipeline.build` downloads JMdict, Tatoeba and two chat corpora into `data\sources\` and writes
the pack, `data\packs\ja\pack.sqlite` (about 6 minutes on this PC, downloads included; they
are kept, so a rebuild skips them). `npm run api` writes the API's types for the web app;
`npm run build` writes the web app to `web\build\`.

Make your account once (it asks for a password twice; nothing shows as you type):

```powershell
cd D:\Projects\GuidedLanguage\server
uv run python -m api.accounts you@example.com
```

Start the server, then open http://localhost:8000:

```powershell
cd D:\Projects\GuidedLanguage\server
uv run python -m api
```

It loads the pack (about 40 seconds) and listens on every address of this PC. The first time,
Windows asks whether Python may use the network: allow it on private networks only, and a phone
on the home network can open `http://<this PC's address>:8000`.

Checks, before every commit (from `server\`): `uv run ruff check .`, `uv run ruff format --check .`,
`uv run pyright`, `uv run lint-imports`, `uv run python -X warn_default_encoding -m pytest`. The
web app: `npm run check` in `web\`. The running app, recorded on a phone and a desktop screen:
`npm run walkthrough` in `web\` (several minutes; four learner servers of about 3 GB each).

If a server is running when the pack is rebuilt, the build leaves the new pack as
`data\packs\ja\pack.partial` and says so: stop the server and rename it to `pack.sqlite`.

## Needs

- **uv** (0.12.23 here) with **Python 3.14** from uv (`server\.python-version`); packages are
  pinned in `server\uv.lock`.
- **Node 26** (26.15.0 here, `C:\Node`); `web\package.json` refuses any other major version.
  Packages are pinned in `web\package-lock.json`.
- **Git**, which the pack build uses to fetch the chat corpora.
- For the walkthrough, **Playwright's Chromium** at the build `@playwright/test` names
  (`npx playwright install chromium`; here in `C:\Playwright`, with `PLAYWRIGHT_BROWSERS_PATH`
  set to it for the user).
- A Japanese serif for the web app: Yu Mincho and BIZ UDMincho come with Windows.
- No GPU.
- The Renshuu import reads its read-only key from the environment variable `read_only_renshuu`;
  type it into your own window, never into a file in this folder.
- Data, all in `data\` (never in git):
  - `users.sqlite`: accounts and study history. It can't be rebuilt; the PC's nightly backup
    copies it.
  - `renshuu\`: the saved Renshuu history.
  - `packs\` (about 1.4 GB) and `sources\` (about 185 MB): rebuilt by `pipeline.build`, so
    the backup skips them.
- Never send anyone `data\users.sqlite`, `data\renshuu\` or the Renshuu key.
