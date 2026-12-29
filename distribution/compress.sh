#!/bin/sh
# Shrinks the built model for the web. Needs Node; the viewer needs three's MeshoptDecoder.
set -e
cd "$(dirname "$0")"
GT="${GLTF_TRANSFORM:-npx --yes @gltf-transform/cli}"
$GT webp station1.raw.glb station1.tmp.glb --quality 85
$GT meshopt station1.tmp.glb station1.glb --level medium
rm station1.tmp.glb
ls -l station1.glb
