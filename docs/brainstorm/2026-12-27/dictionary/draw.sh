#!/bin/sh
# Everything at once: draw.sh PACK FOLDER [PICTURE...], with web/node_modules linked in here.
set -e
here=$(cd "$(dirname "$0")" && pwd)
pack=$(realpath "$1"); mkdir -p "$2"; out=$(realpath "$2"); shift 2
(cd "$here/../../../../server" && uv run python "$here/answers.py" "$pack" "$out")
cp "$here/pictures.json" "$out"
(cd "$here" && node render.mjs "$out")
python3 "$here/draw.py" "$out" "$out" "$@"
