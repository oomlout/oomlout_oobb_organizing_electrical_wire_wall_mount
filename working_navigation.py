"""Publish complete taxonomy navigation. Refresh earlier gland downloads in place."""
from pathlib import Path
import shutil
from PIL import Image
from catalogue import ROOT,records
from working_oomp import write_text
from working_render import stage_for
from working_scad import digest


def leaf(p):
    return ROOT/"navigation_oobb"/Path(*(p[f"taxonomy_{i}"] for i in range(1,7)))


def legacy(p):
    d = p["oobb_details"]
    if d["kind"]!="gland":
        return []
    extra = f"8_wire_outside_diameter_{d['diameter']:g}_wire_inside_diameter_extra"
    oomp = ROOT/"navigation_oomp"/Path(*(p[f"taxonomy_{i}"] for i in range(1,6)))
    paths = [ROOT/"scad_output"/(p["description_main"]+"_"+extra),oomp/extra/"part"]
    if d["diameter"]==6:
        paths.append(ROOT/"navigation_oobb/name_gland/wire_count_default/wire_diameter_default/width_1/height_1/thickness_14")
    return paths


def copy(src,target):
    if not target.exists() or digest(target)!=digest(src):
        shutil.copyfile(src,target)


def main(**kwargs):
    selected = kwargs.get("filter","")
    for folder,p in records(ROOT,selected):
        path = leaf(p)
        prefix = "../"*len(path.relative_to(ROOT).parts)
        write_text(path/"oomp_id.txt",folder.name+"\n")
        write_text(path/"README.md",f'# {p["name_proper"]}\n\n[Assembly and downloads]({prefix}parts/{folder.name}/) | [STL](3dpr.stl)\n')
        copy(folder/"3dpr.stl",path/"3dpr.stl")
        d = p["oobb_details"]
        if d["kind"]=="base":
            continue
        with Image.open(stage_for(folder)/"raw/book_cover.png") as image:
            image.save(folder/"3dpr.png")
            for n in (140,300,600,1000):
                image.resize((n,n),Image.Resampling.LANCZOS).save(folder/f"3dpr_{n}.png")
        if d["kind"]=="corner":
            # The earlier, malformed ID used a Python list from the preceding flat-braid loop.
            old = folder.parent/(folder.name.split("_mm_depth_")[0]+"_mm_depth_2_wire_15_spacing_[12, 3]_wire_ninety_degrees_extra")
            if old.is_dir():
                write_text(old/"README.md",f"# Historical corner ID\n\nThe old filename inherited the flat cable settings. [Open the five-channel model and assembly guide](../{folder.name}/).\n")
        for dest in legacy(p):
            if not dest.is_dir():
                continue
            for file in folder.glob("3dpr*"):
                if (dest/file.name).exists() and file.name!="3dpr_presentation.png":
                    copy(file,dest/file.name)
    if not selected:
        write_text(ROOT/"navigation_oobb/README.md",
                   "# Wire wall mounts\n\n[Size picker](../readme.md) | [Full taxonomy](project/github/oomlout/oomlout_oobb_organizing_electrical_wire/)\n")


if __name__=="__main__":
    main()
