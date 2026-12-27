# Building the wire wall mounts

[Size picker](readme.md) | [Measurements](sizes.csv) | [Definition folders](config/part_details/) | [Combined projects](output/main/)

## Environment

Use Python 3.12 with [OOMP](https://github.com/oomlout/oomlout_oomp_version_5) and its project dependencies importable. Install OpenSCAD Nightly with Manifold, Blender and Bambu Studio. Put them on PATH or set OPENSCAD_EXE, BLENDER_EXE and BAMBU_STUDIO_EXE. From the repository root run

~~~powershell
python -m pip install -r requirements-catalogue.txt
python -m playwright install chromium
python -B -m unittest discover -s tests
python action_make_all.py --filter base_1_width_3_height_12_mm_depth_1_wire_7_5_spacing_6_wire_diameter_extra --slice
python action_make_all.py --slice
python -B working_verify.py --require-slice --scad
python -B action_check_viewers.py
~~~

The filtered command rebuilds the matching print pairs and books. The full command also refreshes the picker, CSV, navigation index and combined 3MFs. The same stages run from working.py. Use --workers 1 to reduce CPU and memory use. Slicing is optional during iteration. Before release run with --slice so the project hashes have matching Bambu Studio evidence.

## Source and geometry

The [populate stage](working_populate.py) declares the two printed roles, fasteners and step order for each definition. Copy an existing working.yaml in config/part_details to add a variant. Edit its dimensions, keep the two piece indices stable and match the folder name to the ID returned by identity(). The OOMP stages materialise the full taxonomy under parts_source and parts. The [OpenSCAD model](source_file/mount.scad) is expanded into the parent layout and each standalone piece.

All 62 original straight print layouts are retained. The original ASCII meshes are reused only when both CAD and STL match [production hashes](config/production.json). Missing or modified pairs are compiled. Use --rebuild-stl to regenerate the selection as binary STLs. Compare the two halves independently since triangulation can change. The new model was compared with the existing straight STLs and both original corner sources using bounds, volume, area and topology.

Two historical corner IDs inherited a flat-braid label. Their CAD and saved dimensions actually specify five round 5 mm channels per arm at 7.5 mm pitch. The active IDs reflect that geometry. The four old gland IDs all ran a default plate routine. The recovered split insert uses the flanged geometry from get_base_gland in scad.py, including the 7 mm barrel, 15 mm gap, 12 mm flanges and four distinct bores. Both halves print on the split plane. The historical 14 mm field stays in the ID. Use the measured insert dimensions for fit.

## Assembly and verification

The assembly stage uses the shared OOBB booklet layout, palette, logo, Blender worker and offline viewer. Temporary render files live in build/mounts. The published files include the two individual print records, print layout, presentation, PDF, pages, cards, parts list, manifest, validation report and standalone HTML. The viewer embeds the final PDF and CSV. Short codes depend on the separate OOMP index. PDF links point to the individual GitHub records.

The [hardware records](source_file/hardware.json) identify the two closing screw lengths, nuts and an illustrative wall screw. Wall fixings must suit the support. The fit check places simplified unthreaded hardware and smaller example jackets between the actual printed meshes. It checks intersection volume. It cannot establish thread engagement, real cable clearance, holding force or mounting strength. The 8 mm channels at 7.5 mm pitch overlap. Choose smaller cables or another spacing.

The complete verification checks both 3MF layouts against the source STLs, bed placement, print inventories, assembly quantities, book links, signatures, page dimensions, offline attachments and local Markdown links. Browser checks run offline. The direct file links remain usable without a separate hosting service.
