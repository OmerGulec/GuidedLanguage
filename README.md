# GuidedLanguage

A Japanese study app: a Python server (FastAPI, fugashi) that also serves a Svelte web app, on
port 8000 of this PC, for the browser here and a phone on the same network. What it is for:
`docs/v1.md`. Where things stand and what is next: `docs/status.md`. How we work on it:
`CLAUDE.md`.

## How to run

In PowerShell, on Windows, from the project's folder (`D:\Projects\GuidedLanguage` on the
owner's PC; any folder works). First time, or after pulling changes:

```powershell
cd server
uv sync
uv run python -m pipeline.build
cd ..\web
npm ci
npm run api
npm run build
```

`pipeline.build` downloads JMdict, Tatoeba, the chats, the talk at work, the manga's words and the
visual novels (`docs\sources.md`) into `data\sources\` and writes
the pack, `data\packs\ja\pack.sqlite` (about 6 minutes at home, 12 on the trip stick, downloads included; they
are kept, so a rebuild skips them). `npm run api` writes the API's types for the web app;
`npm run build` writes the web app to `web\build\`.

Your account is made on the app's first screen, once the server runs. The email is only a name to
sign in with; nothing is sent to it. A forgotten password is replaced from `server\` (it asks twice;
nothing shows as you type), which also makes an account where there is none:

```powershell
uv run python -m api.accounts you@example.com
```

Start the server from `server\`, then open http://localhost:8000:

```powershell
uv run python -m api
```

It loads the pack (about 40 seconds) and listens on every address of this PC. The first time,
Windows asks whether Python may use the network: allow it on private networks only, and a phone
on the home network can open `http://<this PC's address>:8000`. So can anybody else on it, and make an
account of their own, which sees nothing of yours. With no phone to serve, start it
as `uv run python -m api --localhost`: it listens on this PC alone, and Windows doesn't ask.

Checks, before every commit (from `server\`): `uv run ruff check .`, `uv run ruff format --check .`,
`uv run pyright`, `uv run lint-imports`, `uv run python -X warn_default_encoding -m pytest`. The
web app: `npm run check` in `web\`. The running app, recorded on a phone and a desktop screen:
`npm run walkthrough` in `web\` (about 11 minutes).

If a server is running when the pack is rebuilt, the build leaves the new pack as
`data\packs\ja\pack.partial` and says so: stop the server and rename it to `pack.sqlite`.

## Needs

- **uv** (0.12.23 here) with **Python 3.14** from uv (`server\.python-version`); packages are
  pinned in `server\uv.lock`.
- **Node 26** (26.15.0 here, `C:\Node`); `web\package.json` refuses any other major version.
  Packages are pinned in `web\package-lock.json`.
- **Git**, which the pack build uses to fetch the chats, the talk at work, the manga and the novels.
- The SCP stories that have English are in the repository. The rest are only for translating more:
  `uv run python -m pipeline.stories` fetches them, a page at a time, in about an hour and a half.
- For the walkthrough, **Playwright's Chromium** at the build `@playwright/test` names
  (`npx playwright install chromium`; here in `C:\Playwright`, with `PLAYWRIGHT_BROWSERS_PATH`
  set to it for the user).
- A Japanese serif for the web app: Yu Mincho and BIZ UDMincho come with Windows.
- No GPU. Memory, measured on the owner's PC with `capped` (14 December 2026): the server about
  3.5 GB, most of it the pack; the pack build needs up to 6 GB; the tests at 1 GB; the walkthrough
  runs four servers and a browser at once, 15 GB, or fewer with `WALKERS` (`playwright.config.ts`).
  About 2.5 GB of disk for the pack and its sources, and half a GB for the packages.
- The Renshuu import reads its read-only key from the environment variable `read_only_renshuu`;
  type it into your own window, never into a file in this folder.
- Data, all in `data\` (never in git):
  - `users.sqlite`: accounts and study history. It can't be rebuilt; the PC's nightly backup
    copies it.
  - `renshuu\`: the saved Renshuu history.
  - `packs\` (about 1.9 GB) and `sources\` (about 400 MB): rebuilt by `pipeline.build`, so
    the backup skips them.
- Never send anyone `data\users.sqlite`, `data\renshuu\` or the Renshuu key.

## On another PC

Nothing here depends on the owner's PC: the code finds its data beside it, and the tools are the
ones under Needs. Portable copies work without installing anything (unzipped Git, uv and Node,
put on `PATH` for the PowerShell window that uses them). Then:

```powershell
git clone https://github.com/OmerGulec/GuidedLanguage
cd GuidedLanguage
```

and How to run, from the top. The pack build needs the internet once (about 200 MB of
downloads). Each PC keeps its own `data\users.sqlite`, so a new account starts empty; to take
the study history along, copy that file over while no server is running on either PC.

On a PC that isn't yours, start the server with `--localhost`, so its firewall is left as it
was. Signing in to GitHub to push leaves the login in its Windows
Credential Manager (an entry named `git:https://github.com`): remove it before you leave. The
Renshuu key lives only in the window it was typed into.
