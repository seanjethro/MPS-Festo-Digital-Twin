# Distribution, testing and processing stations

A photo-matched 3D model of the first three stations of the Festo MPS line. It is not an exact digital twin.
`dimensions.json` lists the source and confidence of every size.

    pip install build123d trimesh pillow
    python build_model.py    # distribution station: station1.raw.glb
    python build_testing.py  # testing station: testing.raw.glb
    python build_processing.py  # processing station: processing.raw.glb
    ./compress.sh            # writes the three .glb files for the web (meshopt + WebP)

`kit.py` holds the materials and drawing helpers they share. `testing.glb` and `processing.glb` only contain what
those stations have extra: the page copies the table, trolley, panel, regulator, terminal and valves from `station1.glb`.

## Parts as STEP files

`parts/` holds the rotary drive, pusher cylinder and air regulator as STEP files that open in Inventor.
`parts.py` draws them from Festo's published dimension tables, so the overall and mounting sizes are
official. Small details such as grips and roundings are read off the drawings. They are not Festo CAD files.
The suction cup, reed switch and valve block are there too. For the cup and switch the exact model fitted to
the station is a guess, and only the outside size of the valve block is official. The station does not use these three files.

## Viewing it

    npm install              # once: fetches three.js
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
then emptied. Times come from the line video. Station 1 waits until the lift is down, which is an assumption.

`processing.js` runs the rotary table. It turns twice for every workpiece: from the slide to the hole check, then to
the drill, where a clamp holds it. The next arrival turns it to the exit, where a lever kicks it into a carton, as in the
video. Turning, drilling and ejecting times come from the video. The moment of the second turn and the movement of
the probe are assumptions.

## Model structure

Moving parts are separate named nodes: `pusher`, `arm`, `cup` and `piece_red`, `piece_black`, `piece_silver`.
In `testing.glb`: `lift` (z, 91), `ejector` inside it (x, 82), `gauge` (z) and one `chain_link`, laid 15 times by `testing.js`.
In `processing.glb`: `table` and `ejector_arm` (turn about z), `probe` and `drill` (z), `spindle` inside the drill, `clamp`.
Units inside the station are mm: x right, y back, z up. A push moves `pusher` by -80 in y.
Rotate `arm` about y (-90 is pickup) and give `cup` the opposite angle to keep it level.
No manufacturer CAD is included. Wires and tubing are left out on purpose.
