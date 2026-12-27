"""Arrange this project in millimetres. The studio supplies the Blender primitives."""
PART = ROOT / "parts" / "project_github_oomlout_oomlout_oobb_organizing_electrical_wire_base_1_width_5_height_12_mm_depth_4_wire_10_spacing_6_wire_diameter_extra"


def arrange(**kwargs):
    bench(164,pad=False)
    for x in (-30,30):
        for role in ("base","cover"):mesh(ROOT/"build/showcase"/(role+".stl"),pos=(x,0,0))
        for y in (-22.5,22.5):
            hardware("cs12",(x,y,12),shade="black")
            hardware("nut3",(x,y,0))
    for i,c in enumerate(("black","blue","wire","white")):
        y=i*10-15
        cable("Cable run",c,[(-117,y-16,3),(-62,y-2,5),(-37,y,6),(0,y,6),(37,y,6),(64,y,6),(104,y+18,4)],2.8)
    camera(172,(0,0,5),(.5,-1.5,1.65))
