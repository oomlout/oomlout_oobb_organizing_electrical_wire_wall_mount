part = 0;
kind = "base";
width = 2;
height = 3;
depth = 9;
diameter = [12, 3];
flat = true;
pitch = 15;
count = 1;
receiver = 8;
offset = [50, 0, 0];

// OOBB cable holder. Z=0 is the back, channels run along X.
// Choose 0 for both halves, 1 for the back and 2 for the cover.
$fn=50;
half=depth/2;
end=(height-1)*7.5;
lock=end-7.5;
shift=height*7.5-7.5*(width%2);

module closure() {
    translate([0,0,-1]) cylinder(h=depth+2,r=1.8);
    translate([0,0,depth-1.9]) cylinder(h=3.8,r1=1.8,r2=5.4);
    translate([0,0,-1]) cylinder(h=3.5,r=3.462,$fn=6);
    translate([-1.75,-3.25,2.5]) cube([3.5,6.5,0.3]);
    translate([-1.75,-1.75,2.8]) cube([3.5,3.5,0.3]);
}

module strip(top) {
    difference() {
        hull() for(x=[-1,1],y=[-1,1])
            translate([x*(width*7.5-5.5),y*(height*7.5-5.5),0]) cylinder(h=depth,r=5);
        for(s=[-1,1]) {
            translate([0,s*lock,0]) closure();
            if(!top) translate([0,s*end,0]) {
                translate([0,0,-1]) cylinder(h=half+1,r=2.125);
                translate([0,0,half-3]) cylinder(h=6,r1=2.125,r2=5.375);
            }
            if(top) for(i=[0:width-1])
                translate([(i-(width-1)/2)*15,s*end,half-1]) cylinder(h=half+2,r=3.25);
            for(i=[1-width:width-1],y=[lock,end])
                translate([i*7.5,s*y,-1]) cylinder(h=depth+2,r=1.8);
        }
        for(i=[0:count-1])
            translate([-50,(i-(count-1)/2)*pitch,half]) rotate([0,90,0])
                if(flat) hull() for(a=[-0.5,0.5],b=[-5,5]) translate([a,b,0]) cylinder(h=100,r=1);
                else cylinder(h=100,d=diameter);
    }
}

module corner(top) {
    difference() {
        union() {
            translate([0,shift,0]) strip(top);
            translate([shift,0,0]) rotate([0,0,90]) strip(top);
        }
        translate([0,shift-lock,0]) closure();
        translate([shift-lock,0,0]) closure();
    }
}

// Flanged split insert. The nominal 8 mm receiver takes a 7 mm barrel.
module gland() {
    translate([0,0,half]) rotate([90,0,0]) difference() {
        union() {
            cylinder(h=22.5,d=receiver-1,center=true);
            for(s=[-1,1]) translate([0,0,s*9.375]) cylinder(h=3.75,d=12,center=true);
        }
        cylinder(h=24,d=diameter,center=true);
    }
}

module body(top) {
    if(kind=="gland") gland();
    else if(kind=="corner") corner(top);
    else strip(top);
}

module piece(top) {
    intersection() {
        if(kind=="gland") translate([0,0,-half]) body(top);
        else if(top) translate([0,0,depth]) rotate([180,0,0]) body(top);
        else body(top);
        if(kind=="gland") translate([-20,-20,0]) cube([40,40,10]);
        else translate([-150,-150,-1]) cube([300,300,half+1]);
    }
}
if(part==0 || part==1) piece(false);
if(part==0 || part==2) translate(part==0 ? offset : [0,0,0]) piece(true);
