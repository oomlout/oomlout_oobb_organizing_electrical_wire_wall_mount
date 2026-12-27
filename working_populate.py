"""Editable definitions for straight clamps, two-arm mounts and split inserts."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent
FAMILY = "oomlout_oobb_organizing_electrical_wire"
PROJECT = FAMILY+"_wall_mount"
URL = "https://github.com/oomlout/"+PROJECT


def fields(d):
    kind = d["kind"]
    main = "ninety_degrees" if kind=="corner" else kind
    descriptor = f"{main}_{d['width']}_width_{d['height']}_height_{d['depth']}_mm_depth"
    if kind=="gland":
        extra = f"{d['receiver']}_wire_outside_diameter_{d['diameter']:g}_wire_inside_diameter"
    else:
        end = "12_width_3_height_flat_braided" if d["flat"] else f"{d['diameter']:g}_wire_diameter"
        extra = f"{d['count']}_wire_{d['pitch']:g}_spacing_{end}"
    return ("project","github","oomlout",FAMILY,descriptor,extra.replace(".","_")+"_extra")


def identity(d):
    return "_".join(fields(d))


def title(d):
    if d["kind"]=="gland":
        return f"Split insert - {d['diameter']:g} mm bore"
    shape = "Corner" if d["kind"]=="corner" else "Straight"
    size = "12 x 3 flat" if d["flat"] else f"{d['diameter']:g} mm round"
    return f"{shape} {d['width']} x {d['height']} x {d['depth']} mm deep - {d['count']} x {size}"


def placements(d):
    if d["kind"]=="gland":
        return [],[]
    end = 7.5*(d["height"]-1)
    lock = end-7.5
    if d["kind"]=="corner":
        shift = end+7.5*(d["width"]-1)
        # Inner wall seats overlap the crossing arm. Use only the two outer ends.
        return [(0,shift+end),(shift+end,0)],[(0,shift-lock),(0,shift+lock),(shift-lock,0),(shift+lock,0)]
    return [(0,-end),(0,end)],[(0,-lock),(0,lock)]



def instructions(d):
    """Printed roles and purchased parts enter the assembly once each."""
    kind = d["kind"]
    steps = []
    hardware = {}
    if kind=="gland":
        steps.append(dict(title="Seat the cable",add=["lower"],
                          action="Place the first half groove up. Lay the cable between the flanges and check that its jacket sits below the edges."))
        steps.append(dict(title="Pair the halves",add=["upper"],
                          action="Match both flanges and close the halves around the cable. Capture the barrel in a separate 14 mm wide clamp with an 8 mm channel."))
    else:
        wall,locks = placements(d)
        n = len(locks)
        length = 8 if d["depth"]==9 else 12
        hardware["nut"] = dict(source="nut",quantity=n,name="M3 nut")
        hardware["wall"] = dict(source="wall",quantity=len(wall),name="Wall screw (example)")
        hardware["bolt"] = dict(source=f"bolt{length}",quantity=n,name=f"M3 x {length} countersunk")
        nut = "Turn the outer nut on the horizontal arm to match its hex." if kind=="corner" else "Hold them in place while turning the base over."
        pitch = f"{wall[1][1]-wall[0][1]:g} mm apart" if kind=="base" else "at the two free ends"
        steps.append(dict(title="Load the nut pockets",add=["base","nut"],
                          action=f"Press {n} M3 nuts flush into the rear pockets. {nut}"))
        steps.append(dict(title="Fix the wall base",add=["wall"],
                          action=f"Put the back against the support. Use the two countersunk seats {pitch}. Select fixings for the support and seat the heads flush."))
        steps.append(dict(title="Seat the cables",add=["cover"],
                          action="Lay the cables across the grooves. Lower the cover with its grooves facing the cables. Stop if the faces cannot meet without pinching."))
        steps.append(dict(title="Close the holder",add=["bolt"],
                          action=f"Start all {n} M3 x {length} mm countersunk screws. Check thread engagement and rear clearance. Tighten evenly without distorting the cover."))
    return dict(hardware=hardware,steps=steps)


def definition(path):
    d = yaml.safe_load(path.read_bytes())
    kind = d["kind"]
    if kind not in ("base","gland","corner") or path.parent.name!=identity(d):
        raise ValueError(path)
    if kind=="gland":
        if (d["width"],d["height"],d["depth"],d["receiver"])!=(1,1,14,8) or not 0<d["diameter"]<7:
            raise ValueError("Check the insert wall")
    else:
        if d["width"] not in (1,2) or d["depth"] not in (9,12) or d["count"]<1 or d["pitch"]<=0:
            raise ValueError(path)
        if d["flat"] and d["diameter"]!=[12,3]:
            raise ValueError("Expected a 12 x 3 mm slot")
        if kind=="corner" and (d["height"],d["count"],d["pitch"],d["diameter"])!=(5,5,7.5,5):
            raise ValueError("Review corner overlap")
    roles = ["lower","upper"] if kind=="gland" else ["base","cover"]
    names = ["Lower half","Upper half"] if kind=="gland" else ["Wall base","Cover"]
    pieces = d["printed_pieces"]
    if len(pieces)!=2:
        raise ValueError(path)
    for i,(role,name,spec) in enumerate(zip(roles,names,pieces),1):
        if spec!=dict(index=i,role=role,quantity=1,slot=1,plate=1) or type(spec["index"])!=int:
            raise ValueError(path)
        spec.update(name=name,source=f"part_{i}/3dpr")
    segments = fields(d)
    item = dict(name=kind,classification="project",type="github",size="oomlout",color=FAMILY,
                description_main=segments[4],description_extra=segments[5],manufacturer="",part_number="",
                width=d["width"],height=d["height"],depth=d["depth"],thickness=d["depth"],
                full_rotations=[0,0,0],full_shift=[0,0,0],oobb_details=d,assembly_details=instructions(d))
    for i,segment in enumerate(segments,1):
        item[f"taxonomy_{i}"] = segment
    return item


def definitions(**kwargs):
    kwargs.setdefault("root",ROOT)
    kwargs.setdefault("filter","")
    parts = []
    for p in sorted((Path(kwargs["root"])/"config/part_details").glob("*/working.yaml")):
        if kwargs["filter"] in p.parent.name:
            parts.append(definition(p))
    if not parts:
        raise ValueError(f"No matching mount for {kwargs['filter']!r}")
    return parts
