#!/bin/sh
# Packs page, viewer and model into preview.html, one file that opens without a server.
set -e
cd "$(dirname "$0")"
ESBUILD="${ESBUILD:-npx --yes esbuild}"
$ESBUILD viewer.js --bundle --minify --format=esm --outfile=viewer.min.js --log-level=error
python3 - <<'P'
import base64, json, pathlib
files = {n: "data:model/gltf-binary;base64," + base64.b64encode(pathlib.Path(n + ".glb").read_bytes()).decode() for n in ("station1", "testing", "processing")}
js = pathlib.Path("viewer.min.js").read_text().replace("</script", "<\\/script")
page = pathlib.Path("index.html").read_text()
tag = '<script type="module" src="./viewer.js"></script>'
assert tag in page
page = page.replace(tag, f'<script>window.STATION_FILES={json.dumps(files)}</script>\n<script type="module">{js}</script>')
pathlib.Path("preview.html").write_text(page)
P
rm viewer.min.js
ls -l preview.html
