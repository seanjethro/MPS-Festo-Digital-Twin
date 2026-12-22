# Festo MPS | Photo-based reconstruction, revision 2

Open Festo_MPS.blend in Blender 4.4 or later. Switch to Material Preview or render with F12 for textures and studio lighting. The saved render uses 48 adaptive samples, while the six standard previews use 9 denoised samples and the cabinet close-up uses 7 with a local inspection light. The model has one collection for each station. The lab, lights and camera are in a fourth collection. The GLB contains the stations with embedded PBR maps. Use a viewer with environment lighting, transmission and emissive materials. The camera, room, Blender drivers and stage lighting stay in the Blender file.

## Using the mechanism controls

In the Outliner, expand 00 Motion controls. Select an object and open Object Properties > Custom Properties. Keyframe Angle (deg) or Travel (mm). Transfer also drives the eleventh joint, Cup orientation, with the opposite angle. This is a virtual aid for presentation. The linkage has not been verified on the machine. Set all channels to 0 to restore the supplied pose. The Index control represents one 60 degree move. Tool spin represents a full turn.

For example, set Transfer to -90 for pickup, 0 for upright, +90 for placement. The virtual tip moves between X -460 and -130 mm at Y 40 and Z 846 mm in the Blender scene. Lift travel is 169 mm. Move the preview workpieces before testing occupied positions. Workpieces do not automatically attach or release. The static hose routes and cable carrier do not flex. There is no PLC connection, collision simulation or automatic cycle. The mechanism is suitable for keyframing and planning. Validate motion before any engineering use.

For the GLB use the node names in Kinematics.json. glb_axis is a signed local direction and glb_pivot_m is the translation relative to the parent. The export is Y up and uses metres. Divide travel by 1000 and convert angles to radians. Apply the stated delta from rest. Drive the cup orientation separately in your runtime.

## Evidence and scale

The visual reference is the installation photographed in operating_manual/assets. The overview and eight detail photographs show the three cabinets, consoles, transparent magazine, DSNU-8, lift, reject chute, rotary table, XMA2 and controller cabinet. The paired open slides, cable carrier, terminal wiring, asymmetric instrument layout and workpiece proportions follow these views. Loose packaging, the compressor and other room equipment in the photos are excluded.

The local operating manual describes two FX3U-32MT controllers for stations 1 and 2 and a Delta DVP-32ES200T for station 3. That assignment supersedes the conflicting thesis description for this visual revision. Individual PLC cases, wiring labels, valve details, status lamps and cable routes are illustrative. The scene depicts one possible loaded state.

Manual references are Festo Didactic 648811, 648812 and 648813, especially the cover illustrations, design chapters and mounting diagrams on pages 76, 88 and 78 respectively. 648812 pages 83 and 95 give the workpiece height difference and red workpiece height. The 240 mm setting was used for the raised top datum. The precise bracket reference remains uncertain. 648811 describes adjustable stops spanning up to 180 degrees. 648813 describes 60 degree indexing.

The Festo 8033248 / 8033590 trolley data, pages 19 and 22, supplies a reference 350 x 700 mm footprint, 750 mm height and 58 mm cable opening. The older cabinet revision is unconfirmed. See https://media.festo.com/media/114813_documentation.pdf#page=200 for the trolley family. The profile stack is estimated at 25 mm. The feedthrough is a surface representation. The plate centres are 350 mm apart. The assembly has full-scale units. Physical accuracy beyond the listed references is unknown. Official assembly CD drawings were unavailable, and the TU/e digital twin could not be accessed. No OEM CAD or calibrated photogrammetry was used.

Dimensions.csv lists the 4,278 modeled geometry entries in local Blender coordinates and five source references. Bounds describe each mesh or curve in its own frame, before rotation. Parent frames must be composed to obtain absolute dimensions. XYZ rotations are radians. Tiny details, hole and tool profiles, tubing runs, hidden surfaces, material finish and interior fixtures are reconstructed. Some meshes may intersect. Use neither the geometry for fabrication nor the cabling as a wiring diagram.

## Checks

checks.txt records the GLB readback. blender_checks.txt records actual saved-scene control tests. The geometry check evaluates the plate footprints, station origins, all six nest positions, the virtual pickup, lift and chute datums and sample child transforms. The air slide ends at X 169 mm and Z 893 mm. The nearest pocket centre is at X 194 mm at the same support height. Both have Y 40 mm. The drill and gauge axes align with their modeled nest centres. These checks establish internal consistency only. They do not establish swept clearance or reliable physical feeding.

To repeat the checks, use Python with trimesh, NumPy and Pillow for verify.py, and bpy 4.4 for verify_blender.py. Run from the unpacked folder. The Blender and GLB files are self-contained.


