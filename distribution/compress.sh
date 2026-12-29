#!/bin/sh
# Shrinks the built models for the web. Needs Node; the viewer needs three's MeshoptDecoder.
set -e
cd "$(dirname "$0")"
GT="${GLTF_TRANSFORM:-npx --yes @gltf-transform/cli}"
for n in station1 testing processing; do
  $GT webp $n.raw.glb $n.tmp.glb --quality 85
  $GT meshopt $n.tmp.glb $n.glb --level medium
  rm $n.tmp.glb
  ls -l $n.glb
done
