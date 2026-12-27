"""Generate complete and individual print layouts from one parametric model."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
import trimesh

from catalogue import ROOT, records
from working_oomp import write_text


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def offset(d):
    if d["kind"]=="corner":
        return [90,75,0]
    return [20 if d["kind"]=="gland" else 50,0,0]


def source(d,index=0):
    values = dict(part=index,kind=d["kind"],width=d["width"],height=d["height"],depth=d["depth"],
                  diameter=d["diameter"],flat=d.get("flat",False),pitch=d.get("pitch",0),
                  count=d.get("count",1),receiver=d.get("receiver",8),offset=offset(d))
    header = "".join(f"{k} = {json.dumps(v)};\n" for k,v in values.items())
    return header+"\n"+(ROOT/"source_file/mount.scad").read_text(encoding="utf-8")


def compile_mesh(code):
    exe = os.getenv("OPENSCAD_EXE") or shutil.which("openscad") or "C:/Program Files/OpenSCAD (Nightly)/openscad.exe"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        write_text(path/"part.scad",code)
        cmd = [exe,"--hardwarnings","--export-format","binstl","-o","part.stl","part.scad"]
        result = subprocess.run(cmd,cwd=path,capture_output=True,timeout=60,
                                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if result.returncode or b"ERROR:" in result.stderr or b"WARNING:" in result.stderr:
            raise RuntimeError(result.stderr.decode(errors="replace")[-650:])
        mesh = trimesh.load_mesh(path/"part.stl")
        if not mesh.is_volume:
            mesh.update_faces(mesh.area_faces>0)
            mesh.remove_unreferenced_vertices()
        if not mesh.is_volume:
            raise ValueError("OpenSCAD produced an open mesh")
        return mesh


def halves(mesh,d):
    if mesh.body_count!=2 or not mesh.is_volume:
        raise ValueError(f"Expected two closed pieces, got {mesh.body_count}")
    left,right = sorted(mesh.split(only_watertight=False),key=lambda x:x.bounds[0,0])
    right.apply_translation(-np.array(offset(d)))
    for half in (left,right):
        if not half.is_volume or abs(half.bounds[0,2])>1e-5:
            raise ValueError("Check the bed orientation")
    return left,right


def compare(a,b):
    if (a.euler_number!=b.euler_number or not np.allclose(a.bounds,b.bounds,atol=.001)
            or not np.isclose(a.volume,b.volume,rtol=.0001) or not np.isclose(a.area,b.area,rtol=.0001)):
        raise ValueError((a.bounds,b.bounds,a.euler_number,b.euler_number,a.volume,b.volume,a.area,b.area))


def main(**kwargs):
    kwargs.setdefault("workers",3)
    kwargs.setdefault("filter","")
    kwargs.setdefault("rebuild_stl",False)
    baseline = json.loads((ROOT/"config/production.json").read_bytes())

    def build(item):
        folder,part = item
        d = part["oobb_details"]
        scad,stl = folder/"3dpr.scad",folder/"3dpr.stl"
        write_text(scad,source(d))
        ref = baseline.get(folder.name,{})
        if kwargs["rebuild_stl"] or ref.get("scad")!=digest(scad) or not stl.exists() or ref.get("stl")!=digest(stl):
            model = compile_mesh(source(d))
            halves(model,d)
            model.export(stl)
        for i,body in enumerate(halves(trimesh.load_mesh(stl),d),1):
            leaf = folder/f"part_{i}"
            write_text(leaf/"3dpr.scad",source(d,i))
            body.export(leaf/"3dpr.stl")

    with ThreadPoolExecutor(max_workers=kwargs["workers"]) as pool:
        list(pool.map(build,records(ROOT,kwargs["filter"])))


if __name__=="__main__":
    main()
