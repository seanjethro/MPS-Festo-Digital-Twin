# Distribution and testing stations

A photo-matched 3D model of the first two stations of the Festo MPS line. It is not an exact digital twin.
`dimensions.json` lists the source and confidence of every size.

    pip install build123d trimesh pillow
    python build_model.py    # distribution station: station1.raw.glb
    python build_testing.py  # testing station: testing.raw.glb
    ./compress.sh            # writes station1.glb and testing.glb for the web (meshopt + WebP)

`kit.py` holds the materials and drawing helpers both use. `testing.glb` only contains what the testing station
has extra: the page copies the table, trolley, panel, regulator, terminal and valves from `station1.glb`.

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

## The working cycle

`cycle.js` holds the whole cycle as plain numbers: which step, arm angle, pusher travel, workpiece position.
S1 to S6 add up to 7.23 s, as measured in the thesis. The step names, the first swing and the timing inside
each step were matched to the line video. "Pusher returns" as S4 is an assumption, because the video does
not show it.

`testing.js` takes over when the arm lets go. The lift goes up and the height is measured. A 25 mm workpiece is
pushed onto the air slide. A black 22.5 mm one goes back down and onto the reject slide, which holds five and is
then emptied. Times come from the line video. A good workpiece fades out at the end of the slide, because the
third station is not modelled. Station 1 waits until the lift is down, which is an assumption.

## Model structure

Moving parts are separate named nodes: `pusher`, `arm`, `cup` and `piece_red`, `piece_black`, `piece_silver`.
In `testing.glb`: `lift` (z, 91), `ejector` inside it (x, 82), `gauge` (z) and one `chain_link`, laid 15 times by `testing.js`.
Units inside the station are mm: x right, y back, z up. A push moves `pusher` by -80 in y.
Rotate `arm` about y (-90 is pickup) and give `cup` the opposite angle to keep it level.
No manufacturer CAD is included. Wires and tubing are left out on purpose.
