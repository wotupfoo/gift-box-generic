// Parametric gift box with a slip-on lid.
// All measurements in mm. Both pieces print open side up.

/* [Output] */
// Use assembled for inspection only.
// Only spiral_base is a solid vase-mode blank. Slice the regular parts normally.
Part = "assembled"; // [assembled,exploded,open,upper_fitted,section,lower_insert,upper_insert,base,base_ribbon,cap,ribbon,inlay,bow_pair,bow_half,ribbon_plate,long_strip,short_strip,lid_preview,spiral_base]
ExplodeGap = 28;

/* [Gift and fitted inserts] */
// Outside size of the packaged gift. Z is upright.
GiftXYZ = [65,65,18];
Padding = 20;
// Desired closed height before the bow. Grows if needed.
ClosedHeight = 50;
PocketClearance = 0.50;
TrayClearance = 0.90;
Velvet = 1.0;
AirGap = 0.4;
UpperSkin = 1.64;
FingerDiameter = 20;

/* [Base] */
// Nominal horizontal wall thickness. Set Amplitude to 0 for flat sides.
Wall = 0.88;
Amplitude = 1.5;
Pitch = 12;
Floor = 0.68;


/* [Cap] */
// Gap between each base wall and the corresponding inside lip face
Clearance = 0.30;
// Distance the lip extends down the base when fully seated
Lip = 15;
LipWall = 0.88;
LidThickness = 1.28;

/* [Centered lid inlay] */
// Export cap and each enabled decoration separately.
// Import the aligned STLs together as one multipart object, face down.
EnableText = false;
Line1 = "Happy";
Line2 = "Birthday";
// Leave either line empty for a single centered line.
Font = "Liberation Sans:style=Bold";
TextSize = 13;
// Distance between line centers, as a multiple of TextSize.
LinePitch = 1.55;
// Flush insert depth in mm. Keep below LidThickness.
InlayDepth = 0.44;
InlayColor = "White";

// Shift the lettering from the center of the readable lid. Positive Y is up.
TextX = 16;
TextY = -15;

/* [Ribbon and bow] */
// Two flat bands only on the outer lid face, beginning at print Z=0.
EnableRibbon = true;
// Extend the same ribbon onto the lid lip. Works independently of the face.
LidStrips = true;
// Use normal slicing for the two-part base. Spiral mode is single color.
BaseStrips = true;
BottomCross = true;
StripThickness = 0.8;
SeamClearance = 0.4;
AutoPosition = true;
RibbonWidth = 14;
RibbonDepth = 0.44;
// From lid center in mm, positive right, negative left.
RibbonOffsetX = -21;
// From lid center in mm, positive up, negative down. The preview bow follows both offsets.
RibbonOffsetY = 24;
// Preview only. Export bow_pair for printing.
ShowBow = true;
BowScale = 1;
// Ribbon thickness in mm before scaling
BowGauge = 1.60; // [1.4:0.1:1.8]
// Scale the breadth of the curled loops
BowFullness = 1; // [0.95:0.05:1.1]
BoxColor = "FireBrick";
RibbonColor = "White";

/* [Hidden] */
// Export helper can override Part without changing your saved preset.
ExportPart = "";
output = ExportPart == "" ? Part : ExportPart;

has_text = EnableText && (Line1 != "" || Line2 != "");
assert(!has_text || (InlayDepth > 0 && InlayDepth < LidThickness), "InlayDepth must be positive and less than LidThickness.");
assert(!has_text || (TextSize > 0 && LinePitch > 0), "Set positive text size and pitch.");
assert(output != "inlay" || has_text, "Enable text and enter at least one line.");
RimWall=Wall;
gx=GiftXYZ.x;
gy=GiftXYZ.y;
gz=GiftXYZ.z;
assert(min(gx,gy)>=24 && gz>=4 && Padding>=12 && PocketClearance>=0 && TrayClearance>=.3 && min(Velvet,AirGap)>=0 && UpperSkin>=1);
allowance=Wall+Amplitude;
Width=gx+2*(Padding+allowance);
Height=gy+2*(Padding+allowance);
rx=AutoPosition?-.20*(gx+2*Padding):RibbonOffsetX;
ry=AutoPosition?24*(gy+2*Padding)/105:RibbonOffsetY;
bs=AutoPosition?min(BowScale,(Width/2-abs(rx)-Amplitude)/32,(Height/2-abs(ry)-Amplitude)/(13*BowFullness)):BowScale;
band=AutoPosition?min(RibbonWidth,.165*min(Width,Height)):RibbonWidth;
glue=BaseStrips||LidStrips;
target=max(ClosedHeight-LidThickness,Floor+gz+Velvet+AirGap+UpperSkin+4,Floor+Lip+2+Pitch);
t0=.2+ceil((target-.2)/.12-.5000001)*.12;
Tall=t0+(t0-Floor-Lip-2<Pitch-.0000001?.12:0);
seat=Tall-Floor-gz-Velvet-AirGap-UpperSkin-.32;
recess=min(2*gz/3,gz-2);
lo=seat+recess;
hi=UpperSkin+Velvet+AirGap+gz-recess;
ix=gx+2*(Padding-TrayClearance);
iy=gy+2*(Padding-TrayClearance);
ufit=PocketClearance+2*TrayClearance+.4;
fr=min(FingerDiameter/2,gx-10,(Padding-TrayClearance-3)*.64,gy*.38);
assert(seat>=3 && fr>=4 && ufit+3<=Padding-TrayClearance);
assert(!BottomCross || (RibbonDepth>0 && RibbonDepth<Floor));
assert(!glue || (StripThickness>0 && SeamClearance>=0 && Tall-Lip-SeamClearance>.2));
assert(!(glue||BottomCross||EnableRibbon) || (abs(rx)+band/2<Width/2-Amplitude-3 && abs(ry)+band/2<Height/2-Amplitude-3 && band>0));
echo("Lower, upper, seat, closed height",lo,hi,seat,Tall+LidThickness);
echo("Velvet XY",gx-max(14,fr+4),gy-10);
cap_x = Width + 2*(Clearance + LipWall);
cap_y = Height + 2*(Clearance + LipWall);
cap_z = Lip + LidThickness;
eps = 0.01;
rim = Lip + 2;
span = Tall - Floor - rim;
assert(Wall>0 && RimWall>=Wall && Floor>0 && LipWall>0 && LidThickness>0);
assert(Pitch>0 && Amplitude>=0 && span>0 && min(Width,Height)>2*allowance);
assert(Clearance >= 0, "Clearance must be nonnegative.");
assert(Lip > 0 && Lip <= Tall, "Lip must be positive and no greater than Tall.");
assert(!EnableRibbon || (band>0 && RibbonDepth>0 && RibbonDepth<LidThickness));
assert(bs>0);
assert(Wall<=RimWall,"Set RimWall at least as thick as Wall.");
echo("Text enabled",has_text,"Ribbon enabled",EnableRibbon,"Bottom cross",BottomCross);
if(EnableRibbon || BoxSides)
    assert(abs(rx)+band/2 < Width/2-Amplitude-3 && abs(ry)+band/2 < Height/2-Amplitude-3 && band>0,"Move ribbon away from a corner or reduce width.");
echo("Clear XYZ", [Width-2*allowance, Height-2*allowance, Tall-Floor]);
echo("Nominal rim XY", [Width,Height], "Nominal cap opening", [cap_x-2*LipWall,cap_y-2*LipWall]);

// Trace rectangular rings around a wavy centerline. Offset each skin
// along its horizontal normal for consistent XY wall thickness.
wx=Width-RimWall;
wy=Height-RimWall;
nx=max(1,round(wx/Pitch))*16;
ny=max(1,round(wy/Pitch))*16;
nz=max(16,ceil(span/Pitch)*16);
N=2*(nx+ny);
assert(span >= Pitch-0.0000001 && min(wx,wy)>2*Pitch, "Reduce Pitch for this box.");
function taper(x)=0.5-0.5*cos(180*min(1,max(0,x)));
function wave(u,L,h,c)= (glue?taper((abs(u-c)-band/2-1.1)/Pitch):1)*Amplitude*sin(360*u*round(L/Pitch)/L)
    *taper(min(u,L-u)/(Pitch/2))*cos(360*h*max(1,round(span/Pitch))/span)
    *taper(h/min(Pitch/2,span/2));

// k=0 is the floor, k=nz+2 is the rim top.
function point(side,j,k,inner,extra=0)=
    let(L=side%2==0 ? wx : wy, count=side%2==0 ? nx : ny,
        u=L*j/count, h=max(0,min(span,(k-1)*span/nz)),
        z=k==0 ? (inner?Floor:0) : k==nz+2 ? Tall : Floor+h,
        r=(Wall+(RimWall-Wall)*(1-taper(min(h,span-h)/min(3,span/2))))/2,
        c=L/2+[rx,ry,-rx,-ry][side], d=wave(u,L,h,c), slope=(wave(u+.01,L,h,c)-wave(u-.01,L,h,c))/.02,
        offset=(inner?r:-r-extra)/sqrt(1+slope*slope),
        x=j==0 ? (inner?r:-r-extra) : u-slope*offset, y=d+offset,
        xy=side==0?[x,y]:side==1?[wx-y,x]:side==2?[wx-x,wy-y]:[y,wy-x])
    [xy.x+RimWall/2,xy.y+RimWall/2,z];

module shell() {
    // Outer skin up, across the rim, inner skin down. The two horizontal
    // floor faces close the shell. The inner skin starts at Floor.
    rings=2*(nz+3)-1;
    pts=[for(i=[0:rings-1],side=[0:3],
             j=[0:(side%2==0?nx:ny)-1])
        point(side,j,i<=nz+2 ? i : rings-i,i>nz+2)];
    skin=[for(i=[0:rings-2],j=[0:N-1])
        let(a=i*N+j,b=i*N+(j+1)%N)
        each [[a,b+N,b],[a,a+N,b+N]]];
    bottom=[for(j=[0:N-1]) j];
    inside=[for(j=[rings*N-1:-1:(rings-1)*N]) j];
    polyhedron(pts,concat(skin,[bottom,inside]),convexity=30);
}

// The lid follows the same vertical rim, mirrored for face-down printing.
// Negative offsets follow the outward normal of the wavy perimeter.
module outline(gap) {
    polygon([for(side=[0:3],j=[0:(side%2==0?nx:ny)-1])
        let(p=point(side,j,nz+2,false,gap))
        [p.x+Clearance+LipWall, Height-p.y+Clearance+LipWall]]);
}

module lettering() {
    two = Line1 != "" && Line2 != "";
    offset_y = two ? TextSize * LinePitch / 2 : 0;
    // Mirror across Y in print orientation. The assembly flips the cap about X.
    translate([cap_x/2+(TextX),cap_y/2-(TextY)])
        mirror([0, 1, 0])
            for (j = [0:1]) {
                label = j == 0 ? Line1 : Line2;
                if (label != "")
                    translate([0, j == 0 ? offset_y : -offset_y])
                        text(label, size=TextSize, font=Font,
                             halign="center", valign="center", $fn=64);
            }
}

// Both decorations share the exact bed origin of the cap.
module bands() {
    translate([cap_x/2+rx,cap_y/2-ry]) {
        square([band,4*cap_y],center=true);
        square([4*cap_x,band],center=true);
    }
}

module bottom_mask(){
 translate([Width/2+rx,Height/2+ry,-eps]) linear_extrude(height=RibbonDepth+eps) union(){
 square([band,Height*4],center=true); square([Width*4,band],center=true); }
}
module base(){color(BoxColor) difference(){shell();if(BottomCross) bottom_mask();}}
module base_ribbon(){if(BottomCross) color(RibbonColor) intersection(){shell();bottom_mask();}}
module ribbon(){if(EnableRibbon) linear_extrude(height=RibbonDepth) intersection(){outline(Clearance+LipWall); bands();}}

module inlay(extra=0) {
    if (has_text)
        translate([0,0,-extra])
            linear_extrude(height=InlayDepth+extra,convexity=10)
                difference() {
                    intersection() { lettering(); outline(Clearance+LipWall); }
                    if (EnableRibbon) bands();
                }
}

module cap() {
    color(BoxColor) difference() {
        linear_extrude(height=cap_z,convexity=20) outline(Clearance+LipWall);
        translate([0,0,LidThickness])
            linear_extrude(height=Lip+eps,convexity=20) outline(Clearance);
        // Cut the cross past the perimeter, avoiding coincident edges.
        if (EnableRibbon)
            translate([0,0,-eps])
                linear_extrude(height=RibbonDepth+eps) bands();
        inlay(eps);
    }
}

module finished_cap() {
    cap();
    color(InlayColor) inlay();
    color(RibbonColor) ribbon();
}

// Ribbon surface swept outward from the glue plane. The left and right
// edges curl in opposite directions, so a second copy turned 180 fits.
function cubic(a,b,c,d,t) = a*pow(1-t,3)+b*3*t*pow(1-t,2)+c*3*t*t*(1-t)+d*t*t*t;
function bow_curve(t) =
 t<1 ? cubic([3.2,8],[12,10],[21,24],[27.8,17.4],t) :
 t<2 ? cubic([27.8,17.4],[34.6,10.8],[25.8,2.7],[17,2.7],t-1) :
 cubic([17,2.7],[10,2.7],[7,5.7],[3.2,6.4],t-2);
function bow_point(t,u,side,hand)=
 let(p=bow_curve(t),v=bow_curve(t+.0001)-bow_curve(t-.0001),
     n=[-v.y,v.x]/norm(v), a=(p.x-3.2)/27,
     w=(5.0+5.6*a+1.1*sin(180*t/3)+hand*.85*sin(120*t))*BowFullness,
     z=w*u, swell=sin(90*u)*sin(90*u),
     tilt=hand*(.38*cos(100*t)+.12)*u,
     dx=a*(hand*1.8*u-2.4*swell),
     dy=(.35+.65*a)*(tilt*w+1.8*swell)+.58*sin(360*u)*pow(1-a,2),
     q=p+side*n*(BowGauge/2-.18*pow(u,12)))
 [hand*(q.x+dx),q.y+dy,z];
// A ring goes along the outer curve, then returns along the inside.
module silk_loop(hand) {
    m=96; l=18; count=2*(m+1);
    pts=[for(j=[0:l],i=[0:count-1])
      bow_point(3*(i<=m?i:count-1-i)/m,j/l,i<=m?1:-1,hand)];
    walls=[for(j=[0:l-1],i=[0:count-1])
      let(a=j*count+i,b=j*count+(i+1)%count)
      each [[a,b,b+count],[a,b+count,a+count]]];
    ends=[for(i=[0:m-1]) let(a=count-1-i,b=l*count)
      each [[i,a,a-1],[i,a-1,i+1],[i+b,i+1+b,a-1+b],[i+b,a-1+b,a+b]]];
    faces=concat(walls,ends);
    polyhedron(pts,hand==1?faces:[for(f=faces)[f[2],f[1],f[0]]],convexity=12);
}
function rounded(x)=sign(x)*pow(abs(x),.48);
module silk_knot(){
    m=64; l=22;
    pts=[for(j=[0:l],i=[0:m-1])
      let(u=j/l, t=i*360/m, b=pow(u,5), y=rounded(sin(t)),
      w=5.9+.95*pow(y,2)+.7*sin(180*u)-2*b,
      h=6.7+.8*sin(180*u)-2.2*b)
      [w*rounded(cos(t))+.82*u*y, max(0,h*y+h-.56+1.55*b), 8.25*u]];
    walls=[for(j=[0:l-1],i=[0:m-1])
      let(a=j*m+i,b=j*m+(i+1)%m)
      each [[a,b+m,b],[a,a+m,b+m]]];
    polyhedron(pts,concat(walls,[[for(i=[0:m-1]) i],
      [for(i=[m*(l+1)-1:-1:m*l]) i]]),convexity=8);
}
module bow_half(){
    scale(bs) union(){
       silk_knot();
       for(hand=[-1,1]) silk_loop(hand);
    }
}
module bow_display() {
    color(RibbonColor)
        for (r=[0,180]) rotate([0,0,r]) rotate([90,0,0]) bow_half();
}
module display_lid() {
    translate([-Clearance-LipWall,Height+Clearance+LipWall,LidThickness])
        rotate([180,0,0]) finished_cap();
    if (ShowBow)
        translate([Width/2+rx,Height/2+ry,LidThickness]) bow_display();
}

module spiral_base() {
    pts=[for(k=[0:nz+2],side=[0:3],j=[0:(side%2==0?nx:ny)-1])
          point(side,j,k,false)];
    faces=[for(k=[0:nz+1],j=[0:N-1])
        let(a=k*N+j,b=k*N+(j+1)%N)
        each [[a,b+N,b],[a,a+N,b+N]]];
    polyhedron(pts,concat(faces,[[for(j=[0:N-1]) j],
        [for(j=[(nz+3)*N-1:-1:(nz+2)*N]) j]]),convexity=30);
}
// Each tray is generated in its own print orientation. The cap flips over in use.
module rounded_layer(w,h,r,z){
 translate([0,0,z])linear_extrude(height=.01)
 offset(r=r,$fn=64)square([w-2*r,h-2*r],center=true);
}
module fitted(top=false){
 h=top?hi:lo;
 start=top?UpperSkin:seat;
 delta=top?ufit:PocketClearance;
 w=gx+2*delta; d=gy+2*delta;
 z=top?-1:max(.8,seat-2.4);
 color("White")difference(){
  hull()for(a=[[.4,0],[0,.4],[0,h-1],[1,h-.01]])
      rounded_layer(ix-2*a.x,iy-2*a.x,6-a.x,a.y);
  cuts=[[0,start],[0,h-1],[1,h],[1,h+1]];
  for(k=[0:2]) hull()for(a=[cuts[k],cuts[k+1]])
      rounded_layer(w+2*a.x,d+2*a.x,.45+a.x,a.y);
  for(s=[-1,1]) translate([s*(gx/2+(top?fr/2:PocketClearance)),0,z])
    cylinder(h=h-z+1,r=top?fr:min(fr*1.25,Padding-TrayClearance-PocketClearance-2.5),$fn=96);
 }
}
long=floor((Tall-Lip-SeamClearance-.2+.0000001)*10)/10;
short=cap_z-min(.2,EnableRibbon?RibbonDepth/2:.2);
module strip(top){cube([band,top?short:long,StripThickness]);}
module attached(top=false){
 over=(top?Clearance+LipWall:0)+StripThickness/2;
 h=top?short:long;
 color(RibbonColor)for(s=[-1,1]){
  translate([rx,s*(Height/2+over),h/2])cube([band,StripThickness,h],center=true);
  translate([s*(Width/2+over),ry,h/2])cube([StripThickness,band,h],center=true);
 }
}
module scene(mode){
 spread=mode=="exploded";
 gap=spread?ExplodeGap:0;
 dx=spread?(Width+gap+2*(Clearance+LipWall+Amplitude))/2:0;
 translate([-dx,0,0]){
  translate([-Width/2,-Height/2,0]){base();base_ribbon();}
  if(BaseStrips)translate([0,0,.2])attached();
  z=Floor+(spread?Tall+gap:0);
  giftz=z+seat+(spread?recess+gap:0);
  roof=spread?giftz+gz+gap+hi:Floor+lo+hi;
  translate([0,0,z])fitted();
  color("Ivory")translate([-gx/2,-gy/2,giftz])cube(GiftXYZ);
  if(mode!="open"){
   translate([0,0,roof])rotate([180,0,0])fitted(true);
   if(Velvet>0)color("Black")translate([0,0,roof-UpperSkin-Velvet/2])cube([gx-max(14,fr+4),gy-10,Velvet],center=true);
  }
 }
 if(mode!="open" && mode!="upper_fitted"){
  z=Tall+(spread?Lip+gap:0);
  translate([dx-Width/2,-Height/2,z])display_lid();
  if(LidStrips)translate([dx,0,z-Lip])attached(true);
 }
}
if(output=="lower_insert") fitted();
else if(output=="upper_insert") fitted(true);
else if(output=="base")base();
else if(output=="base_ribbon")base_ribbon();
else if(output=="cap")cap();
else if(output=="ribbon")ribbon();
else if(output=="inlay")inlay();
else if(output=="bow_half")bow_half();
else if(output=="bow_pair")for(i=[0,1])translate([0,i*32*bs,0])bow_half();
else if(output=="long_strip")strip(false);
else if(output=="short_strip")strip(true);
else if(output=="ribbon_plate")for(i=[0:3])translate([i*(band+4),0,0]){
 if(BaseStrips)strip(false);
 if(LidStrips)translate([0,BaseStrips?long+4:0,0])strip(true);
}
else if(output=="lid_preview")display_lid();
else if(output=="spiral_base")spiral_base();
else if(output=="section")intersection(){scene(mode="assembled");translate([-2*Width,0,-1])cube([4*Width,2*Height,Tall+cap_z+100*bs]);}
else scene(output);
