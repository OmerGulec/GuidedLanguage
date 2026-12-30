"""Running the server: `uv run python -m api [PORT] [--localhost]`.

It listens on every address of this computer, so a phone on the same network can reach it
(docs/v1.md: local hosting), or with `--localhost` on this computer alone. Make an account first
with `uv run python -m api.accounts EMAIL`, and build the web app with `npm run build` in `web/`;
without it only the API is served.
"""

import sys

import uvicorn

import console
from api.app import address, create_app, now
from api.web import BUILD
from api.word_pages import read_word_pages
from store.paths import PACK, USERS

DEFAULT_PORT = 8000

if __name__ == "__main__":
    console.use_utf8()
    host, arguments = address(sys.argv[1:])
    match arguments:
        case []:
            port = DEFAULT_PORT
        case [number] if number.isdigit():
            port = int(number)
        case _:
            raise SystemExit("usage: python -m api [PORT] [--localhost]")
    built_web = BUILD if BUILD.is_dir() else None
    app = create_app(USERS, PACK, now, built_web=built_web, word_pages=read_word_pages())
    # What a learner looks up, their own sentences among it, is in the addresses it would print.
    uvicorn.run(app, host=host, port=port, access_log=False)
