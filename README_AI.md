# Wire mount records

<!-- workshop:start -->
## Recreate the featured design

[Design](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/README.md) · [Part notes](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/README_AI.md) · [Edit inputs](config/part_details/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/working.yaml) · [Resolved record](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/working.yaml) · [Populated record](parts_source/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/working.yaml)

Full ID `project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra`

Input | Value
---|---
`kind` | `base`
`width` | `1`
`height` | `5`
`depth` | `12`
`count` | `4`
`pitch` | `10`
`diameter` | `6`
`flat` | `False`

Run from the repository root with Python 3.12 and OpenSCAD on PATH. The output goes to `build/recreate/` under this ID. This exports the committed geometry. Use the source workflow below after changing parameters.

```python
from pathlib import Path
import subprocess
import shutil

part = Path("parts") / "project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra"
output = Path("build") / "recreate" / part.name
output.mkdir(parents=True, exist_ok=True)
cad = shutil.which("openscad")
if not cad:
    raise FileNotFoundError("OpenSCAD")
files = ['3dpr.scad', 'part_1/3dpr.scad', 'part_2/3dpr.scad']
for name in files:
    dst = output / Path(name).with_suffix(".stl")
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([cad, "-o", str(dst), str(part / name)], check=True)
    assert dst.stat().st_size > 84, dst
```

To rebuild from the editable definition, run `python action_make_all.py --filter project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra` from the repository root. This updates published files and can also refresh shared indexes.

**Check the result** — Confirm the number of paths and their pitch in both halves. Check the selected profile and closure depth before fitting cables. Measure the cable jackets without compressing them. This example is the four-way 6 mm round version.

[Layout SCAD](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/3dpr.scad) · [Layout STL](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/3dpr.stl) · [Printer project](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/working.3mf) · [Plate assignments](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/plates.yaml) · [Assembly PDF](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/assembly/assembly_instructions.pdf) · [First of 2 indexed pieces](parts/project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra/part_1/)

## Rebuild the documentation

Edit the full-ID YAML in `config/part_details/` and preserve its taxonomy.

Edit [working_ai.yaml](working_ai.yaml) for descriptions, links and individual design notes. The [templates](showcase/templates/) control the layout. Install the documentation dependencies with `python -m pip install -r showcase/requirements.txt`.

Each design has its own `parts/<full-id>/README_AI.md`. Run `python working_showcase.py` to refresh the workshop sections and `python working_showcase.py --check` to detect drift. Run `python working_showcase.py --render` to rebuild the [Blender scene](showcase/workshop.blend).
<!-- workshop:end -->

Each [editable definition](config/part_details/) produces two indexed physical pieces and one assembly booklet. [Make-all](action_make_all.py) connects the populate, OOMP, CAD, fit, print, render, book, navigation and documentation stages.

The active catalogue has 62 straight clamps, four flanged inserts and two corner clamps. The [build guide](CATALOGUE_BUILD.md) records the historical naming and gland geometry corrections. Full part IDs keep the original project namespace and numeric separators. The old bracketed corner paths are reference links only.

The [dimension table](sizes.csv) lists channel sizes, mounting coordinates, closing screw coordinates, counts and downloads. All dimensions are in millimetres. The origin is the centre of the straight holder or the intersection of the arm centrelines. The fastener and cable models in the books illustrate placement. No physical fit testing is recorded.
