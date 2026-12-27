"""Fit the real print meshes and simplified, unthreaded hardware in millimetres."""
from itertools import combinations
import numpy as np
import trimesh
from working_populate import placements


def screw(length,head_depth,head_radius):
    profile = [[0,-length],[1.5,-length],[1.5,-head_depth],[head_radius,0],[0,0]]
    return trimesh.creation.revolve(profile,sections=36)


def nut():
    outer = trimesh.creation.cylinder(5.5/np.sqrt(3),2.4,sections=6)
    hole = trimesh.creation.cylinder(1.56,4,sections=36)
    return trimesh.boolean.difference([outer,hole],engine="manifold").apply_translation([0,0,1.2])


def wire_size(d):
    if d.get("flat"):
        return "10 x 2 mm flat"
    if d["kind"]=="gland":
        return d["diameter"]-.5
    return min(d["diameter"]-.5,d["pitch"]-1 if d["count"]>1 else 8)


def examples(d):
    z = d["depth"]/2
    size = wire_size(d)
    if d["kind"]=="gland":
        return trimesh.creation.cylinder(size/2,segment=[[0,-16,z],[0,16,z]])
    strands = []
    corner = d["kind"]=="corner"
    half = (d["width"]*15-1)/2+ (4 if corner else 9)
    shift = 30+7.5*(d["width"]-1) if corner else 0
    for i in range(d["count"]):
        y = shift+(i-(d["count"]-1)/2)*d["pitch"]
        if d["flat"]:
            strands.append(trimesh.creation.box([2*half,10,2]).apply_translation([0,y,z]))
        else:
            strands.append(trimesh.creation.cylinder(size/2,segment=[[-half,y,z],[half,y,z]]))
            if corner:
                strands.append(trimesh.creation.cylinder(size/2,segment=[[y,-half,z],[y,half,z]]))
    return trimesh.util.concatenate(strands)


def fitted(folder,d):
    z = d["depth"]
    back,front = [trimesh.load_mesh(folder/f"part_{i}/3dpr.stl") for i in (1,2)]
    if d["kind"]=="gland":
        back.apply_transform(np.diag([1,-1,-1,1]))
        back.apply_translation([0,0,z/2])
        front.apply_translation([0,0,z/2])
        return dict(lower=back,upper=front,wire=examples(d)),{}
    front.apply_transform(np.diag([1,-1,-1,1]))
    front.apply_translation([0,0,z])
    walls,closures = placements(d)
    points = dict(wall=[(x,y,z/2) for x,y in walls],bolt=[(x,y,z) for x,y in closures],
                  nut=[(x,y,0) for x,y in closures])
    return dict(base=back,cover=front,wire=examples(d),nut=nut(),
                bolt=screw(8 if z==9 else 12,1.6,3),wall=screw(12,2.3,3)),points


def group(mesh,name,locs):
    copies = []
    for i,point in enumerate(locs):
        body = mesh.copy()
        # Only the outer socket on the rotated arm retains the rotated hex.
        if name=="nut" and i==3:
            body.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))
        copies.append(body.apply_translation(point))
    return trimesh.util.concatenate(copies)


def check(folder,d):
    meshes,points = fitted(folder,d)
    for name,locs in points.items():
        meshes[name] = group(meshes[name],name,locs)
    checks = {}
    for (key,a),(other,b) in combinations(meshes.items(),2):
        hit = trimesh.boolean.intersection([a,b],engine="manifold")
        volume = abs(float(np.einsum("ij,ij->",hit.triangles[:,0],hit.triangles_cross)/6)) if len(hit.faces) else 0
        if volume>.0002:
            raise ValueError((folder.name,key,other,volume))
        checks[f"{key}/{other}"] = volume
    return checks
