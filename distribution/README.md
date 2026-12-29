# Distribution station

A photo-matched 3D model of the Festo MPS distribution station. It is not an exact digital twin.
`dimensions.json` lists the source and confidence of every size.

    pip install build123d trimesh pillow
    python build_model.py    # writes station1.raw.glb
    ./compress.sh            # writes station1.glb for the web (meshopt + WebP)

## Parts as STEP files

`parts/` holds the rotary drive, pusher cylinder and air regulator as STEP files that open in Inventor.
`parts.py` draws them from Festo's published dimension tables, so the overall and mounting sizes are
official. Small details such as grips and roundings are read off the drawings. They are not Festo CAD files.
The suction cup, reed switch and valve block are there too. For the cup and switch the exact model fitted to
the station is a guess, and only the outside size of the valve block is official. The station does not use these three files.

## Viewing it

    ./preview.sh             # writes preview.html, one file that opens by double-clicking

`index.html` and `viewer.js` are the same page for use inside a site. They need `three@0.180`
(newer versions no longer include the GTAO shading pass used here).

## Model structure

Moving parts are separate named nodes: `pusher`, `arm`, `cup` and `piece_red`, `piece_black`, `piece_silver`.
Units inside the station are mm: x right, y back, z up. A push moves `pusher` by -80 in y.
Rotate `arm` about y (-90 is pickup) and give `cup` the opposite angle to keep it level.
No manufacturer CAD is included. Wires and tubing are left out on purpose.
