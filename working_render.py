"""Render only changed assembly views in the shared OOBB Blender studio."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import copy
import hashlib
import json
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory
from PIL import Image

from catalogue import ROOT,records
from working_fit import fitted,group

TOOLS = ROOT/"components/wire_assembly"
CACHE = ROOT/"build/mounts"


def stage_for(folder):
    return CACHE/hashlib.sha256(folder.name.encode()).hexdigest()[:16]


def scene(folder,d):
    meshes,points = fitted(folder,d)
    stage = stage_for(folder)
    raw = stage/"raw"
    raw.mkdir(parents=True,exist_ok=True)
    for key,locs in points.items():
        meshes["set_"+key] = group(meshes[key],key,locs)
    for key,mesh in meshes.items():
        mesh.export(stage/(key+".stl"))

    def obj(key,height=0):
        role = dict(wire="wire",nut="steel",bolt="fastener",wall="steel").get(key.removeprefix("set_"),"teal")
        return [str(stage/(key+".stl")),role,[0,0,height],[0,0,0]]

    jobs = []

    def job(name,objects,eye=(1.15,-1.55,1.5),size=540):
        jobs.append(dict(target=str(raw/(name+".png")),objects=objects,eye=list(eye),size=size))

    for key in meshes:
        if key!="wire" and not key.startswith("set_"):
            job("part_"+key,[obj(key)],(1.2,-1.6,-1.4) if key in ("base","upper") else (1.2,-1.6,1.4),380)
    if d["kind"]=="gland":
        opened = [obj("lower"),obj("wire")]
        done = opened+[obj("upper")]
        job("step_01",[obj("lower"),obj("wire",5)])
        job("step_02",opened+[obj("upper",9)])
        job("winding",[obj("lower"),obj("upper",10)],(1.5,-1,0.6))
    else:
        rear = [obj("base"),obj("set_nut")]
        mounted = rear+[obj("set_wall")]
        opened = mounted+[obj("wire")]
        closed = opened+[obj("cover")]
        done = closed+[obj("set_bolt")]
        job("step_01",[obj("base"),obj("set_nut",-10)],(1.15,-1.55,-1.5))
        job("step_02",rear+[obj("set_wall",17)])
        job("step_03",opened+[obj("cover",17)])
        job("step_04",closed+[obj("set_bolt",d["depth"]+5)])
        job("winding",rear,(0,0,-1))
    job("routing",opened,(0,0,1))
    job("book_cover",done,size=720)
    return jobs


def main(**kwargs):
    jobs = []
    for folder,p in records(ROOT,kwargs.get("filter","")):
        jobs.extend(scene(folder,p["oobb_details"]))
    exe = os.getenv("BLENDER_EXE") or shutil.which("blender")
    if not exe:
        raise FileNotFoundError("Set BLENDER_EXE or add Blender to PATH")
    cachefile = CACHE / "render_hashes.json"
    previous = json.loads(cachefile.read_bytes()) if cachefile.exists() else {}
    worker = hashlib.sha256((TOOLS / "render.py").read_bytes()).hexdigest()

    def sig(job):
        return hashlib.sha256(
            (
                worker
                + json.dumps(job, sort_keys=True)
                + "".join(
                    hashlib.sha256(Path(i[0]).read_bytes()).hexdigest()
                    for i in job["objects"]
                )
            ).encode()
        ).hexdigest()

    hashes = {job["target"]: sig(job) for job in jobs}

    def current(target):
        return dict(
            source=hashes[target],
            image=hashlib.sha256(Path(target).read_bytes()).hexdigest(),
        )

    pending = [
        job
        for job in jobs
        if not Path(job["target"]).is_file()
        or previous.get(job["target"]) != current(job["target"])
    ]
    print(f"Rendering {len(pending)} of {len(jobs)} views", flush=True)

    def run(batch):
        selected = pending[batch::2]
        if not selected:
            return
        # Blender and its STL importer have narrower path limits than Python.
        # Render a short, self-contained batch and publish only complete files.
        with TemporaryDirectory(prefix="wire-") as temp:
            scratch = Path(temp)
            staged = copy.deepcopy(selected)
            inputs = {}
            for i, job in enumerate(staged):
                job["target"] = str(scratch / f"view_{i}.png")
                for item in job["objects"]:
                    name = item[0]
                    if name not in inputs:
                        source = scratch / f"mesh_{len(inputs)}.stl"
                        shutil.copyfile(name, source)
                        inputs[name] = str(source)
                    item[0] = inputs[name]
            file = scratch / "jobs.json"
            file.write_text(json.dumps(staged), encoding="utf-8")
            with (CACHE / f"blender_{batch}.log").open("w") as log:
                subprocess.run(
                    [exe, "--background", "--factory-startup", "--python-exit-code", "1",
                     "--python", str(TOOLS / "render.py"), "--", str(file)],
                    stdout=log, stderr=subprocess.STDOUT, check=True,
                )
            for job, destination in zip(staged, selected, strict=True):
                with Image.open(job["target"]) as rendered:
                    if not rendered.getchannel("A").getbbox():
                        raise ValueError(f"Blank assembly view {destination['target']}")
                shutil.copyfile(job["target"], destination["target"])

    with ThreadPoolExecutor(max_workers=min(2,kwargs.get("workers",2))) as pool:
        list(pool.map(run, range(2)))
    previous.update({p: current(p) for p in hashes})
    cachefile.write_text(json.dumps(previous, indent=2), encoding="utf-8")

if __name__=="__main__":
    main()
