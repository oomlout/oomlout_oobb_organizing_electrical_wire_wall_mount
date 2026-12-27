"""Publish the selector, inventory, assembly links and dimensional reference."""
import csv
import io
from pathlib import Path

from catalogue import ROOT,records
from working_populate import PROJECT,URL,title,placements
from working_oomp import write_text
from working_assembly import notes,print_note,sample,NOTICE

RAW = f"https://raw.githubusercontent.com/oomlout/{PROJECT}/main/parts"
HOST = "project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_3_height_12_mm_depth_1_wire_7_5_spacing_8_wire_diameter_extra"


def spec(d):
    kind = d["kind"]
    if kind=="gland":
        return f"{d['diameter']:g} mm bore"
    cable = "12 x 3 flat" if d["flat"] else f"{d['diameter']:g} mm"
    return f"{d['count']} x {cable}"


def row(p):
    d = p["oobb_details"]
    wall,locks = placements(d)
    key = p["id"]
    kind = d["kind"]
    return dict(id=key,style=kind,grid_width=d["width"],grid_height=d["height"],taxonomy_depth_mm=d["depth"],
                channels_per_arm=d.get("count",1),profile="12 x 3 flat" if d.get("flat") else "round",
                bore_mm="" if d.get("flat") else d["diameter"],pitch_mm=d["pitch"] if d.get("count",1)>1 else "",
                fixing_centres_xy_mm=" | ".join(f"{x:g} {y:g}" for x,y in wall),
                closing_centres_xy_mm=" | ".join(f"{x:g} {y:g}" for x,y in locks),m3_nuts=len(locks),
                m3_screws=len(locks),screw_length_mm=("" if kind=="gland" else (8 if d["depth"]==9 else 12)),
                wall_fixings=len(wall),notes=notes(d),guide=p["link_github"],stl=f"{RAW}/{key}/3dpr.stl",
                project=f"{RAW}/{key}/working.3mf",pdf=f"{RAW}/{key}/assembly/assembly_instructions.pdf",
                offline=f"{RAW}/{key}/assembly/assembly_instructions.html")


def csv_text(items):
    stream = io.StringIO()
    writer = csv.DictWriter(stream,fieldnames=list(row(items[0][1])),lineterminator="\n")
    writer.writeheader()
    for _,p in items:
        writer.writerow(row(p))
    return stream.getvalue()


def fit(d):
    wall,locks = placements(d)
    if d["kind"]=="gland":
        return (f"Overall length 22.5 mm. Use a [single-channel 8 mm clamp]({URL}/tree/main/parts/{HOST}) with a 14 mm wide body. "
                "The 8 mm size in the ID identifies the receiving channel. The insert alone has no fastening hardware.")
    if d["kind"]=="base":
        pitch = f" at {d['pitch']:g} mm centres" if d["count"]>1 else ""
        body = (f"Body {15*d['width']-1} x {15*d['height']-1} x {d['depth']} mm. "
                f"Across the clamp, {spec(d)}{pitch}. Wall screw spacing {wall[1][1]*2:g} mm. "
                f"Cover screw spacing {locks[1][1]*2:g} mm.")
    else:
        body = (f"Two {d['width']*15-1} mm wide arms, 12 mm deep. With the elbow at the origin, "
                f"the outer wall holes are at (0, {wall[0][1]:g}) and ({wall[1][0]:g}, 0) mm. "
                f"The cover screws sit {locks[0][1]:g} and {locks[1][1]:g} mm along each axis.")
    return body+" The wall seats have a 4.25 mm bore and a 7.5 mm mouth. Use the countersinks in the base before adding the cover."


def guide(p):
    key = p["id"]
    d = p["oobb_details"]
    a = p["assembly_details"]
    lines = ["# "+title(d),"",f"[Size picker]({URL}#choose-a-holder) | [Both halves](3dpr.stl) | [P1S project](working.3mf) | [OpenSCAD](3dpr.scad) | [Label](label_oomp.svg)","",
             f"[Assembly PDF](assembly/assembly_instructions.pdf) | [Download offline guide]({RAW}/{key}/assembly/assembly_instructions.html) | [Parts CSV](assembly/parts.csv)","",
             "![Fitted and open views](3dpr_presentation.png)","",fit(d),"",notes(d),"",sample(d)+" "+NOTICE,"",
             "## Print and gather","",print_note(d)+" The P1S project uses PLA in slot 1, a 0.4 mm nozzle and 0.2 mm layers.",""]
    for item in d["printed_pieces"]:
        i = item["index"]
        lines.append(f"- 1 [{item['name']}](part_{i}/) ([STL](part_{i}/3dpr.stl))")
    for k,item in a["hardware"].items():
        lines.append(f"- {item['quantity']} x {item['name']}")
    if a["hardware"]:
        lines.extend(["","The illustrated wall screw is a 3 mm countersunk wood screw, 12 mm long. Choose the thread and length for your support. The drawing uses simplified fasteners."])
        if d["depth"]==9:
            lines.extend(["","The 8 mm closing screws leave about 1 mm of rear clearance in the 9 mm body. Test nut engagement before mounting. A 12 mm screw can project into the support."])
    lines.extend(["","## Assembly",""])
    for i,step in enumerate(a["steps"],1):
        lines.append(f"{i}. [{step['title']}](assembly/cards/step_{i:02d}.png) - {step['action']}")
    lines.extend(["","![Illustrated assembly sequence](assembly/pages/page_04.png)","",
                  f"[Editable definition](../../config/part_details/{key}/working.yaml) | [OOMP record](working.yaml) | [Plate report](plates.yaml) | [Piece manifest](pieces.json)",""])
    return "\n".join(lines)


def selector(items):
    groups = {}
    for f,p in items:
        d = p["oobb_details"]
        groups.setdefault((d["kind"],bool(d.get("flat"))),[]).append((f,p))
    example = next((f for f,p in items if p["oobb_details"].get("count")==4 and p["oobb_details"]["diameter"]==6),items[0][0])
    lines = ["# OOBB wire wall mounts","",
             "Fix the base to a support, lay the cables across the grooves and screw down the cover. Each print file contains both halves of one holder.","",
             "[Choose a holder](#choose-a-holder) | [Measurements and downloads](sizes.csv) | [Combined P1S projects](output/main/) | [Build instructions](CATALOGUE_BUILD.md)","",
             f"[![Assembled clamp and open cable path](parts/{example.name}/3dpr_presentation.png)](parts/{example.name}/)","",
             f"[Example assembly book](parts/{example.name}/assembly/assembly_instructions.pdf) | [Download offline viewer]({RAW}/{example.name}/assembly/assembly_instructions.html)","",
             "Save the HTML file and open it locally. It contains the illustrated pages, a printable PDF and the parts list.","",
             "## Choose a holder","",
             "[Round cables](#round-cables) | [Flat braid](#flat-braid) | [Corner mounts](#corner-mounts) | [Split inserts](#split-inserts)","",
             "Measure the outside of the jacket. The numbers describe the CAD openings in mm. Allow for printer variation. Choose a 14 or 29 mm body width to open the matching guide and files.","",
             "**Fit limit** - Two 8 mm round cables cannot sit side by side at 7.5 mm pitch. The two overlapping channels are retained for smaller jackets.",""]
    for flat,name in ((False,"Round cables"),(True,"Flat braid")):
        lines.extend(["### "+name,"","Channels | Pitch / depth | Body width","---|---|---"])
        lookup = {}
        for f,p in groups.get(("base",flat),[]):
            d = p["oobb_details"]
            design = (d["count"],str(d["diameter"]),d["pitch"],d["depth"])
            lookup.setdefault(design,[]).append((d["width"],f.name,d))
        for (n,diam,pitch,depth),choices in sorted(lookup.items(),key=lambda pair:(pair[0][0],pair[0][3],pair[0][1])):
            label = spec(choices[0][2])
            spacing = f"{pitch:g}" if n>1 else "-"
            links = " / ".join(f"[{w*15-1} mm](parts/{key}/)" for w,key,d in sorted(choices))
            if n==2 and diam=="8":
                label += " (overlap)"
            lines.append(f"{label} | {spacing} / {depth} | {links}")
        lines.append("")
    lines.extend(["### Corner mounts","","Each arm has five 5 mm channels at 7.5 mm pitch. The cable groups cross separate arms. Leave room outside the holder for any bend.",""])
    for f,p in groups.get(("corner",False),[]):
        lines.append(f"- [{15*p['width']-1} mm wide arms](parts/{f.name}/)")
    lines.extend(["","### Split inserts","",f"Fit two flanged halves around a smaller lead, then capture them in the [single 8 mm channel with a 14 mm body](parts/{HOST}/). The barrel measures 7 mm across, with 15 mm between flanges. The 6 mm bore leaves a 0.5 mm nominal wall.",""])
    for f,p in sorted(groups.get(("gland",False),[]),key=lambda pair:pair[1]["oobb_details"]["diameter"]):
        lines.append(f"- [{spec(p['oobb_details'])}](parts/{f.name}/)")
    lines.extend(["","## Mounting order","",
                  "1. Seat the M3 nuts in the back before it goes against the support.",
                  "2. Fasten the base through the two countersunk wall holes. Choose the fasteners for the support.",
                  "3. Lay the cables in the grooves. Bring the faces together without crushing the jackets.",
                  "4. Start the closing screws and check engagement before tightening. The 9 mm and 12 mm clamps use different screw lengths.","",
                  "The 3MFs include the two printed halves. Hardware and example cables are separate. "+NOTICE,"",
                  "[Browse by taxonomy](navigation_oobb/) | [Design notes](README_AI.md) | [OOBB base](https://github.com/oomlout/oomlout_oobb_version_5)",""])
    return "\n".join(lines)


def main(**kwargs):
    selected = kwargs.get("filter","")
    items = records(ROOT,selected)
    for f,p in items:
        write_text(f/"README.md",guide(p))
    if not selected:
        write_text(ROOT/"readme.md",selector(items))
        write_text(ROOT/"sizes.csv",csv_text(items))


if __name__=="__main__":
    main()
