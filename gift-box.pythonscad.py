"""Gift box | Open this file in PythonSCAD 1.2.2. F5 previews, F6 writes print files.
All dimensions in millimetres. X is right, Y is up on the readable gift face.
The origin is centered on the floor. The print lid is inverted about X.
"""
import math as m
from pathlib import Path
import pythonscad as cad

# Hack to open the Custimizer dialog box
from PyQt6.QtWidgets import QApplication, QDockWidget

for dock in QApplication.allWidgets():
    if isinstance(dock, QDockWidget):
        print("dock=",dock.windowTitle())
        if "customizer" in dock.windowTitle().lower():
            dock.show()
            dock.raise_()
            break
# End hack

params = cad.Customizer()

display_tab = params.group('01  Display')
display_tab.add_parameter('View', 'Assembly', options=['Assembly', 'Exploded', 'Base', 'Lid face', 'Lid print', 'Bow print', 'Ribbon plate', 'Open', 'Upper fitted', 'Lower insert', 'Upper insert', 'Underside', 'Section'])
display_tab.add_parameter('Exploded gap', 28.0, range=(5.0, 80.0, 1.0), description='Clear gap above the rim in mm.')
display_tab.add_parameter('F6 export', 'All', options=['All', 'Lid', 'Base', 'Bow', 'Ribbons', 'Inserts', 'Off'])
display_tab.add_parameter('Output folder', 'gift-exports', description='Relative to this file, or enter an absolute path.')

display_tab.add_parameter('Combined layouts',True,description='With All, also arrange three print jobs inside the usable area.')
display_tab.add_parameter('Usable XY',[290.,290.],description='Available rectangle in mm after allowing for margins and purge tower.')
display_tab.add_parameter('Individual spares',False,description='Also export one file per side strip.')

sizing_tab = params.group('02  Sizing')
sizing_tab.add_parameter('Gift XYZ', [65.0, 65.0, 18.0], description='Outside dimensions of the inner box including its lid, in mm.')
sizing_tab.add_parameter('Border', 20.0, description='Minimum distance from gift to each side wall.')
sizing_tab.add_parameter('Closed height', 50.0, description='Target excluding bow. Grows automatically for tall gifts.')
sizing_tab.add_parameter('Pocket clearance', 0.5, description='Per side.')
sizing_tab.add_parameter('Tray clearance', 0.9, description='Per side at wave peaks.')
sizing_tab.add_parameter('Upper velvet', 1.0, description='Total liner and glue thickness. Zero for bare PLA.')
sizing_tab.add_parameter('Gap above gift', 0.4)
sizing_tab.add_parameter('Finger diameter', 20.0)
sizing_tab.add_parameter('Upper skin', 1.64)

shell_tab = params.group('03  Shell')
shell_tab.add_parameter('Wall', 0.88, step=0.02)
shell_tab.add_parameter('Floor', 0.68, step=0.05)
shell_tab.add_parameter('amp', 1.5, step=0.1, description='Wave amplitude in mm. Zero makes straight sides.')
shell_tab.add_parameter('Wave pitch', 12.0)
shell_tab.add_parameter('Solid vase blank', False, description='Base export only. Use spiral mode on this solid blank.')

lid_tab = params.group('04  Lid')
lid_tab.add_parameter('Clearance per side', 0.3, step=0.05)
lid_tab.add_parameter('Overlap', 15.0)
lid_tab.add_parameter('Lip wall', 0.88, step=0.02)
lid_tab.add_parameter('Face thickness', 1.28)

ribbon_tab = params.group('05  Ribbon')
ribbon_tab.add_parameter('Face cross', True)
ribbon_tab.add_parameter('Side treatment', 'Glue strips', options=['Glue strips', 'Inlaid sides', 'None'])
ribbon_tab.add_parameter('Base sides', True)
ribbon_tab.add_parameter('Lid sides', True)
ribbon_tab.add_parameter('Bottom cross', True, description='Flush inlay on the bed side of the base.')
ribbon_tab.add_parameter('Strip thickness', 0.8, step=0.1)
ribbon_tab.add_parameter('Seam clearance', 0.4, step=0.05)
ribbon_tab.add_parameter('Band width', 14.0)
ribbon_tab.add_parameter('Inlay depth', 0.44, step=0.05)
ribbon_tab.add_parameter('Automatic position', True)
ribbon_tab.add_parameter('Ribbon offset X', -21.0, description='Positive moves right.')
ribbon_tab.add_parameter('Ribbon offset Y', 24.0, description='Positive moves toward the back.')

sculpted_tab = params.group('06  Sculpted bow')
sculpted_tab.add_parameter('Include bow', True)
sculpted_tab.add_parameter('Bow scale', 1.0, step=0.05)
sculpted_tab.add_parameter('Ribbon gauge', 1.6, range=(1.4, 1.8), step=0.05)
sculpted_tab.add_parameter('Loop fullness', 1.0, range=(0.95, 1.1), step=0.05)

lettering_tab = params.group('07  Lettering')
lettering_tab.add_parameter('Enable lettering', False)
lettering_tab.add_parameter('First line', 'Happy')
lettering_tab.add_parameter('Second line', 'Birthday')
lettering_tab.add_parameter('Font', 'Liberation Sans:style=Bold')
lettering_tab.add_parameter('Type size', 13.0)
lettering_tab.add_parameter('Text X', 16.0, description='Set both offsets to zero to center.')
lettering_tab.add_parameter('Text Y', -15.0)

colors_tab = params.group('08  Colors')
colors_tab.add_parameter('Box color', 'FireBrick')
colors_tab.add_parameter('Ribbon and bow', 'White')
colors_tab.add_parameter('Lettering color', 'White')

# All geometry functions close over this evaluation only.
def build(params):
    view = params['View']
    lift = params['Exploded gap']
    print('Gift box | View =', view)
    job = params['F6 export']
    path = params['Output folder']
    contents = params['Gift XYZ']
    padding = params['Border']
    target_h = params['Closed height']
    fit = params['Pocket clearance']
    margin = params['Tray clearance']
    liner = params['Upper velvet']
    air = params['Gap above gift']
    grip = params['Finger diameter']
    roof = params['Upper skin']
    wall = params['Wall']
    floor = params['Floor']
    amp = float(params['amp'])
    pitch = params['Wave pitch']
    vase = params['Solid vase blank']
    gap = params['Clearance per side']
    lip = params['Overlap']
    skirt = params['Lip wall']
    plate = params['Face thickness']
    face = params['Face cross']
    side_mode = params['Side treatment']
    base_side = params['Base sides']
    lid_side = params['Lid sides']
    bottom = params['Bottom cross']
    thick = params['Strip thickness']
    seam = params['Seam clearance']
    glue = side_mode == 'Glue strips' and (base_side or lid_side)
    wrap_lid = side_mode == 'Inlaid sides' and lid_side
    wrap_box = side_mode == 'Inlaid sides' and base_side
    band = params['Band width']
    depth = params['Inlay depth']
    position_auto = params['Automatic position']
    rx = params['Ribbon offset X']
    ry = params['Ribbon offset Y']
    bow_on = params['Include bow']
    scale = params['Bow scale']
    gauge = params['Ribbon gauge']
    fullness = params['Loop fullness']
    letter = params['Enable lettering']
    lines = [params['First line'], params['Second line']]
    font = params['Font']
    size = params['Type size']
    tx = params['Text X']
    ty = params['Text Y']
    red = params['Box color']
    white = params['Ribbon and bow']
    ink = params['Lettering color']

    gx,gy,gz=map(float,contents)
    if min(gx,gy)<24 or gz<4 or padding<12 or min(air,liner,fit)<0 or margin<0.3 or roof<1 or grip<=0:
        raise ValueError("Gift minimum 24 x 24 x 4. Border at least 12. Check fit and liner values.")
    W,H=[d+2*(padding+amp+wall) for d in (gx,gy)]
    T=max(target_h-plate, floor+gz+liner+air+roof+4, floor+lip+2+pitch)
    T=.20+m.ceil((T-.20)/.12-.5-1e-7)*.12
    if T-floor-lip-2<pitch-1e-7: T+=.12
    seat=round(T-floor-gz-liner-air-roof-.32,6)
    recess=min(2*gz/3,gz-2)
    lower_h=seat+recess
    upper_h=roof+liner+air+gz-recess
    ix,iy=gx+2*(padding-margin),gy+2*(padding-margin)
    upper_fit=fit+2*margin+.4
    radius=min(grip/2,gx-10,(padding-margin-3)*.64,gy*.38)
    hx=gx/2+radius*.5
    if seat<3 or radius<4 or upper_fit+3>padding-margin:
        raise ValueError("Increase border or closed height, or reduce clearances.")
    if position_auto:
        rx,ry=-.20*(gx+2*padding),24*(gy+2*padding)/105
        scale=min(scale,(W/2-abs(rx)-amp)/32,(H/2-abs(ry)-amp)/(13*fullness))
        band=min(band,.165*min(W,H))
    print("Closed height",round(T+plate,3),"Tray footprint",ix,iy,"Lower and upper heights",lower_h,upper_h)
    print("Cut one velvet rectangle",gx-max(14,radius+4),"x",gy-10,"mm" if liner else "mm (disabled)")
    Lx,Ly = W-wall,H-wall
    span = T-floor-lip-2
    if min(wall,floor,skirt,plate,lip,pitch,scale,gauge,fullness)<=0 or min(amp,gap,padding)<0:
        raise ValueError("Check positive dimensions and nonnegative gap, padding and amplitude.")
    if min(Lx,Ly)<=2*pitch or span<pitch-1e-7:
        raise ValueError("Reduce the wave pitch or the lid overlap for this size.")
    if (letter or face) and not 0<depth<plate:
        raise ValueError("Inlay depth must be between zero and the lid face thickness.")
    if bottom and not 0<depth<floor:
        raise ValueError("Bottom inlay depth must be positive and below floor thickness.")
    if glue and (thick<=0 or seam<0 or T-lip-seam<=0.2):
        raise ValueError("Check glue strip dimensions.")
    if face or bottom or glue or wrap_box or wrap_lid:
        if band<=0 or min(W/2-abs(rx),H/2-abs(ry)) < band/2+amp+3:
            raise ValueError("Move the ribbon away from a corner or reduce its width.")
    if vase and (wrap_box or bottom):
        raise ValueError("Switch off the bottom cross and inlaid base sides for a single-color spiral base.")
    if bow_on and (abs(rx)+32*scale>W/2+gap+skirt-amp or abs(ry)+13*scale*fullness>H/2+gap+skirt-amp):
        print("Check bow overhang at the lid edge.")
    print("Conservative interior XYZ (mm)",[round(d,3) for d in (W-2*(amp+wall),H-2*(amp+wall),T-floor)])

    def taper(u):
        return .5-.5*m.cos(m.pi*min(1,max(0,u)))

    def wave(x,length,h,center,amplitude):
        # Blend the wave down on each side of a common flat landing.
        # Keep that landing through the rim and lip so clearance is preserved.
        blend=taper((abs(x-center)-band/2-1.1)/pitch) if glue else 1.
        return (blend*amplitude*m.sin(m.tau*x*round(length/pitch)/length)*taper(min(x,length-x)*2/pitch)
                *m.cos(m.tau*h*round(span/pitch)/span)*taper(2*h/pitch))

    def ring(h,offset):
        # Displace perpendicular to each horizontal wave so the shell stays a consistent gauge.
        out=[]
        for side,length in enumerate([Lx,Ly,Lx,Ly]):
            center=length/2+[rx,ry,-rx,-ry][side]
            count=round(length/pitch)*16 if amp else 1
            for k in range(count):
                u=length*k/count
                slope=(wave(u+.01,length,h,center,amp)-wave(u-.01,length,h,center,amp))/.02
                r=offset/m.hypot(1,slope)
                a=(u-slope*r if k else offset)
                b=wave(u,length,h,center,amp)+r
                x,y=[(a,b),(Lx-b,a),(Lx-a,Ly-b),(b,Ly-a)][side]
                out.append([x-Lx/2,y-Ly/2])
        return out

    print("Shell | amp =",amp,"mm | nominal XY =",round(W,3),round(H,3),
          "| points per ring =",len(ring(span,0.0)))

    def strips(n,steps):
        faces=[]
        for j in range(steps):
            for i in range(n):
                a,b=j*n+i,j*n+(i+1)%n
                faces.extend([[a,b+n,b],[a,a+n,b+n]])
        return faces

    def loft(rows):
        n=len(rows[0])
        end=n*len(rows)
        faces=strips(n,len(rows)-1)+[list(range(n)),list(range(end-1,end-n-1,-1))]
        return cad.polyhedron([p for row in rows for p in row],faces)

    def body(solid=False):
        n=m.ceil(span/pitch)*16 if amp else 1
        levels=[(span*j/n,floor+span*j/n) for j in range(n+1)]+[(span,T)]
        def layer(h,z,r):
            return [[x,y,z] for x,y in ring(h,r)]
        rows=[layer(0,0,-wall/2)]+[layer(h,z,-wall/2) for h,z in levels]
        if not solid:
            rows.extend(layer(h,z,wall/2) for h,z in reversed(levels))
        return loft(rows)

    def cross(y):
        return (cad.square([band,4*H],center=True) | cad.square([4*W,band],center=True)).translate([rx,y,0])

    def base_parts():
        shell=body()
        if not (wrap_box or bottom):
            return {"Base":shell}
        mask=None
        if wrap_box:
            border=cad.square([3*W,3*H],center=True)-cad.square([W-2*(wall+amp+1),H-2*(wall+amp+1)],center=True)
            mask=(cross(ry)&border).linear_extrude(height=T+2).translate([0,0,-1])
        if bottom:
            # Base prints upright. Only the lid uses a mirrored Y offset.
            inset=cross(ry).linear_extrude(height=depth+1).translate([0,0,-1])
            mask=inset if mask is None else mask|inset
        key="Bottom ribbon" if bottom and not wrap_box else "Side ribbon"
        return {"Base":shell-mask,key:shell&mask}

    # The four base strips end below the removable skirt. Both strips overlap
    # the exposed edge of a face inlay without extending beyond the face.
    long_len=round(m.floor((T-lip-seam-.20+1e-7)*10)/10,2)
    short_len=round(lip+plate-min(.2,depth/2 if face else .2),3)
    sides=("front","right","back","left")
    def strip_files():
        files={}
        layout=None
        placed_strips={}
        if glue:
            y=0
            for group,enabled,length in [('base',base_side,long_len),('lid',lid_side,short_len)]:
                if not enabled:
                    continue
                piece=cad.cube([band,length,thick])
                for i,side in enumerate(sides):
                    files['ribbon-'+group+'-'+side]=piece
                    placed=piece.translate([i*(band+4),y,0])
                    placed_strips[group.title()+" strip - "+side]=placed.color(white)
                    layout=placed if layout is None else layout|placed
                y+=length+4
        return files,layout,placed_strips

    def upright_strips(is_lid,xshift,z,extra):
        over=(gap+skirt if is_lid else 0)+thick/2+extra
        height=short_len if is_lid else long_len
        X,Y=W/2+over,H/2+over
        for x,y,a in [(rx,-Y,0),(X,ry,90),(rx,Y,0),(-X,ry,90)]:
            yield cad.cube([band,thick,height],center=True).rotate([0,0,a]).translate([x+xshift,y,z+height/2]).color(white)

    def lid_parts():
        def outline(extra):
            return cad.polygon([[x,-y] for x,y in reversed(ring(span,-wall/2-extra))])
        outer,inner=outline(gap+skirt),outline(gap)
        def slab(profile,z0,z1):
            return profile.linear_extrude(height=z1-z0).translate([0,0,z0])
        case=slab(outer,0,plate+lip)-slab(inner,plate,plate+lip+1)
        mask=cross(-ry)
        # The side cutter runs through the skirt and a short distance under
        # the face. This avoids cutting along the corrugated inner boundary.
        cutter=slab(mask,-1,depth) if face else None
        if wrap_lid:
            core=cad.square([W-2*(amp+1),H-2*(amp+1)],center=True)
            tabs=slab(mask-core,-1 if face else plate,plate+lip+1)
            cutter=tabs if cutter is None else cutter|tabs
        ribbon=None
        if cutter is not None:
            ribbon=case&cutter
            case=case-cutter
        accents={}
        if ribbon is not None:
            accents["Ribbon"]=ribbon
        words=[s for s in lines if s.strip()]
        if letter and words:
            label=None
            for i,s in enumerate(words):
                y=ty+((len(words)-1)/2-i)*size*1.55
                glyph=cad.text(s,size=size,font=font,halign="center",valign="center").translate([tx,y,0])
                label=glyph if label is None else label|glyph
            label=label.mirror([0,1,0])&outer
            if face:
                label=label-mask
            case=case-slab(label,-1,depth)
            accents["Lettering"]=slab(label,0,depth)
        return {"Lid case":case,**accents}

    # Each loop is swept from the vertical glue plane toward the free edge.
    # Its width, roll and curvature change along the three cubic arcs.
    def spine(t):
        curves=[[(3.2,8),(12,10),(21,24),(27.8,17.4)],
                [(27.8,17.4),(34.6,10.8),(25.8,2.7),(17,2.7)],
                [(17,2.7),(10,2.7),(7,5.7),(3.2,6.4)]]
        i=max(0,min(2,int(t)))
        u=t-i
        w=[(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3]
        return [sum(a*b for a,b in zip(w,axis)) for axis in zip(*curves[i])]

    def loop(hand):
        n,k=96,18
        count=2*(n+1)
        pts=[]
        for j in range(k+1):
            u=j/k
            swell=m.sin(m.pi*u/2)**2
            for i in range(count):
                t=3*min(i,count-1-i)/n
                x,y=spine(t)
                dx,dy=[b-a for a,b in zip(spine(t-.0001),spine(t+.0001))]
                a=(x-3.2)/27
                width=(5+5.6*a+1.1*m.sin(m.pi*t/3)+hand*.85*m.sin(m.tau*t/3))*fullness
                tilt=hand*(.38*m.cos(m.radians(100*t))+.12)*u
                d=(1 if i<=n else -1)*(gauge/2-.18*u**12)/m.hypot(dx,dy)
                x+=a*(hand*1.8*u-2.4*swell)-dy*d
                y+=(.35+.65*a)*(tilt*width+1.8*swell)+.58*m.sin(m.tau*u)*(1-a)**2+dx*d
                pts.append([hand*x,y,width*u])
        faces=[]
        for j in range(k):
            for i in range(count):
                a,b=j*count+i,j*count+(i+1)%count
                faces.extend([[a,b,b+count],[a,b+count,a+count]])
        for i in range(n):
            a,b=count-1-i,k*count
            faces.extend([[i,a,a-1],[i,a-1,i+1],[i+b,i+1+b,a-1+b],[i+b,a-1+b,a+b]])
        return cad.polyhedron(pts,faces if hand>0 else [f[::-1] for f in faces])

    def knot():
        def rounded(x):
            return m.copysign(abs(x)**.48,x) if abs(x)>1e-10 else 0.
        rows=[]
        for j in range(23):
            u=j/22
            b=u**5
            row=[]
            for i in range(64):
                t=m.tau*i/64
                y=rounded(m.sin(t))
                w=5.9+.95*y*y+.7*m.sin(m.pi*u)-2*b
                h=6.7+.8*m.sin(m.pi*u)-2.2*b
                row.append([w*rounded(m.cos(t))+.82*u*y,max(0,h*y+h-.56+1.55*b),8.25*u])
            rows.append(row)
        return loft(rows)

    def make_bow():
        return ((knot()|loop(1)|loop(-1))*scale).color(white)

    def package(source,target,title,groups):
        # PythonSCAD writes named meshes. Only physically joined volumes
        # share a component parent. Keep loose pieces as distinct build items.
        import zipfile
        import xml.etree.ElementTree as ET
        from uuid import uuid4
        ns='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'
        prod='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
        ET.register_namespace('',ns[1:-1])
        ET.register_namespace('p',prod[1:-1])
        with zipfile.ZipFile(source) as src:
            key=next(k for k in src.namelist() if k.lower()=='3d/3dmodel.model')
            root=ET.fromstring(src.read(key))
            for meta in root.findall(ns+'metadata'):
                if meta.get('name')=='Title': meta.text=title
            res=root.find(ns+'resources')
            bed=root.find(ns+'build')
            by_id={o.get('id'):o for o in res.findall(ns+'object')}
            items={by_id[it.get('objectid')].get('name'):it for it in bed.findall(ns+'item')}
            # Native files can reference yellow at object level but use
            # a different uniform color on every triangle. Align both.
            for part in by_id.values():
                colors={(f.get('pid'),f.get('p1')) for f in part.iter(ns+'triangle')}
                if len(colors)==1:
                    pid,idx=colors.pop()
                    if pid and idx is not None:
                        part.set('pid',pid)
                        part.set('pindex',idx)
            for label,names in groups.items():
                if len(names)<2: continue
                parent=str(1+max(int(x.get('id','0')) for x in res))
                obj=ET.SubElement(res,ns+'object',{'id':parent,'name':label,'type':'model',prod+'UUID':str(uuid4())})
                refs=ET.SubElement(obj,ns+'components')
                for name in names:
                    child=items[name]
                    attrs={'objectid':child.get('objectid'),prod+'UUID':str(uuid4())}
                    if child.get('transform'): attrs['transform']=child.get('transform')
                    ET.SubElement(refs,ns+'component',attrs)
                    bed.remove(child)
                ET.SubElement(bed,ns+'item',{'objectid':parent,prod+'UUID':str(uuid4())})
            with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as dst:
                for k in src.namelist():
                    dst.writestr(k,ET.tostring(root,encoding='utf-8',xml_declaration=True) if k==key else src.read(k))

        # Optional Bambu-compatible copy. Same mesh IDs and transforms as the
        # portable file. Logical filament numbers follow first use of each color.
        if not groups or not any(len(v)>1 for v in groups.values()): return
        import json
        cfg=ET.Element('config')
        colors=[]
        all_objects={o.get('id'):o for o in res.findall(ns+'object')}
        def meta(node,k,v):
            ET.SubElement(node,'metadata',key=k,value=str(v))
        for item in bed.findall(ns+'item'):
            uid=item.get('objectid')
            parent=all_objects[uid]
            entry=ET.SubElement(cfg,'object',id=uid)
            meta(entry,'name',parent.get('name'))
            ids=[c.get('objectid') for c in parent.iter(ns+'component')] or [uid]
            for i,num in enumerate(ids):
                part=all_objects[num]
                mat=res.find(ns+"basematerials[@id='%s']"%part.get('pid'))
                if mat is None or part.get('pindex') is None:
                    print("No uniform material for",part.get('name'),"keeping portable file only.")
                    return
                rgb=mat[int(part.get('pindex'))].get('displaycolor')[:7]
                if rgb not in colors: colors.append(rgb)
                slot=colors.index(rgb)+1
                if i==0: meta(entry,'extruder',slot)
                p=ET.SubElement(entry,'part',id=num,subtype='normal_part')
                meta(p,'name',part.get('name'))
                meta(p,'extruder',slot)
        settings={'filament_colour':colors,'filament_type':['PLA']*len(colors),
                  'printer_model':'Bambu Lab H2D','printer_variant':'0.4',
                  'printer_settings_id':'Bambu Lab H2D 0.4 nozzle','nozzle_diameter':['0.4','0.4'],
                  'layer_height':'0.12','initial_layer_print_height':'0.2',
                  'wall_loops':'2','wall_generator':'arachne','enable_support':'0'}
        for node in root.findall(ns+'metadata'):
            if node.get('name')=='Application':
                node.text='BambuStudio-02.00.00.00'
        maker=ET.Element(ns+'metadata',name='Designer')
        maker.text='PythonSCAD gift box'
        root.insert(0,maker)
        tag=ET.Element(ns+'metadata',name='BambuStudio:3mfVersion')
        tag.text='1'
        root.insert(0,tag)
        variant=target.with_name(title+'-H2D.3mf')
        with zipfile.ZipFile(target) as original,zipfile.ZipFile(variant,'w',zipfile.ZIP_DEFLATED) as dst:
            for k in original.namelist():
                data=original.read(k)
                if k==key: data=ET.tostring(root,encoding='utf-8',xml_declaration=True)
                if k=='[Content_Types].xml' and b'Extension="config"' not in data:
                    data=data.replace(b'</Types>',b'<Default Extension="config" ContentType="application/octet-stream"/></Types>')
                dst.writestr(k,data)
            dst.writestr('Metadata/model_settings.config',ET.tostring(cfg,encoding='utf-8',xml_declaration=True))
            dst.writestr('Metadata/project_settings.config',json.dumps(settings))
        print("H2D copy",variant.name,"filaments",colors)

    def tray_ring(w,h,r,z):
        pts=[]
        for i in range(4):
            x=(w/2-r)*[1,-1,-1,1][i]
            y=(h/2-r)*[1,1,-1,-1][i]
            for j in range(17):
                t=(i+j/16)*m.pi/2
                pts.append([x+r*m.cos(t),y+r*m.sin(t),z])
        return pts

    def insert(upper):
        # Both pieces print flat side down. The upper piece is inverted for use.
        height=upper_h if upper else lower_h
        start=roof if upper else seat
        slop=upper_fit if upper else fit
        w,h=gx+2*slop,gy+2*slop
        outer=loft([tray_ring(ix-2*d,iy-2*d,6-d,z) for d,z in
                    [(.4,0),(0,.4),(0,height-1),(1,height)]])
        pocket=loft([tray_ring(w+2*d,h+2*d,.45+d,z) for d,z in
                     [(0,start),(0,height-1),(1,height),(1,height+1)]])
        result=outer-pocket
        for sign in (-1,1):
            z=-1 if upper else max(.8,seat-2.4)
            x=hx if upper else gx/2+fit
            r=radius if upper else min(radius*1.25,padding-margin-fit-2.5)
            result=result-cad.cylinder(h=height-z+1,r=r,fn=96).translate([sign*x,0,z])
        return result

    def is_preview():
        try:
            return bool(preview)  # supplied by PythonSCAD in the GUI
        except NameError:
            return bool(getattr(cad,"preview",False))

    def destination(folder):
        if not folder.strip():
            raise ValueError("Empty output folder.")
        target=Path(folder.strip()).expanduser()
        if target.is_absolute():
            return target
        if target.anchor:
            raise ValueError("Use a full drive path or an ordinary relative folder.")
        model=cad.modelpath()
        for source in (model, globals().get("__file__")):
            if source:
                p=Path(source)
                if p.is_absolute() and p.suffix.lower() in (".py",".scad") and p.is_file():
                    return p.parent/target
        print("No saved design path available. Using the user home directory.")
        return Path.home()/"PythonSCAD"/"gift-box"/target

    def run():
        strip_set,layout,strips_3mf=strip_files()
        assembly=view in ('Assembly','Exploded','Section')
        want_base=job in ('Base','All')
        want_lid=job in ('Lid','All')
        want_bow=job=='Bow' or (job=='All' and bow_on)
        base=base_parts() if assembly or view in ('Base','Underside') or (want_base and not vase) else {}
        lid=lid_parts() if assembly or view.startswith('Lid') or want_lid else {}
        half=make_bow() if want_bow or view=='Bow print' or (bow_on and (assembly or view=='Lid face')) else None
        if half is not None:
            pair=half | half.translate([0,32*scale,0])
        # The two materials share the same shell as a CSG operand. In F5,
        # drawing a live intersection can paint the whole operand white.
        # Evaluate each part separately, THEN apply its display color.
        # The original unevaluated parts are used for printing below.
        palette={"Bottom ribbon":white,"Base":red,"Lid case":red,"Ribbon":white,"Side ribbon":white,"Lettering":ink}
        def display(parts,resolve):
            for name,solid in parts.items():
                mesh=cad.render(solid,convexity=32) if resolve else solid
                yield mesh.color(palette[name])
        def printable(parts):
            return {name:solid.color(palette[name]) for name,solid in parts.items()}

        # Offsets are display-only. The split is visible from overhead too.
        spread = view == 'Exploded'
        clear = max(5.0,float(lift)) if spread else 0.
        dx = (W+2*(gap+skirt+amp)+clear)/2 if spread else 0.
        shown=[]
        if view in ("Lower insert","Upper insert"):
            shown.append(insert(view=="Upper insert").color("White"))
        if view in ("Open","Upper fitted","Exploded","Section"):
            if view in ("Open","Upper fitted"):
                shown.extend(display(base,wrap_box or bottom))
                if glue and base_side: shown.extend(upright_strips(False,0,.2,0))
            def layer(part,z):
                shown.append(part.translate([-dx,0,z]))
            layer(insert(False).color("White"),floor+(T+clear if spread else 0))
            gift_z=floor+seat+(T+clear+recess+clear if spread else 0)
            layer(cad.cube([gx,gy,gz],center=True).color("Ivory"),gift_z+gz/2)
            if view!="Open":
                z=floor+lower_h+upper_h if not spread else gift_z+gz+clear+upper_h
                layer(insert(True).rotate([180,0,0]).color("White"),z)
                if liner:
                    layer(cad.cube([gx-max(14,radius+4),gy-10,liner],center=True).color("Black"),z-roof-liner/2)

        if view=='Ribbon plate':
            if layout is None:
                raise ValueError("Select Glue strips and enable at least one set of sides.")
            shown.append(layout.color(white))
        if view=='Underside':
            shown.extend(p.rotate([180,0,0]).translate([0,0,T]) for p in display(base,wrap_box or bottom))
        if assembly and glue and base_side:
            shown.extend(upright_strips(False,-dx,.20,clear*.33))
        if assembly or view=='Base':
            for p in display(base,wrap_box or bottom):
                shown.append(p.translate([-dx,0,0]) if spread else p)
        if view=='Lid print':
            shown.extend(display(lid,True))
        if view=='Bow print':
            shown.append(pair)
        if assembly or view=='Lid face':
            top=(T if assembly else lip)+plate+(lip+clear if spread else 0.)
            if glue and lid_side:
                shown.extend(upright_strips(True,dx,top-plate-lip,clear*.33))
            # Lift inlays completely out of the lip even with side stripes enabled.
            rise=(clear+plate+(lip if wrap_lid else 0.)) if spread else 0.
            for name,p in zip(lid,display(lid,True)):
                dz=rise if name!='Lid case' else 0.
                shown.append(p.rotate([180,0,0]).translate([dx,0,top+dz]))
            if bow_on:
                for angle,sign in [(0,-1),(180,1)]:
                    pos=[dx+rx,ry+sign*clear*.60,top+rise+clear]
                    shown.append(half.rotate([90,0,0]).rotate([0,0,angle]).translate(pos))
            if spread:
                print("EXPLODED | base X %.2f | lid X %.2f | rim gap %.2f mm" % (-dx,dx,clear))
        if view=='Section':
            clip=cad.cube([4*W,2*H,4*T+200],center=True).translate([0,H,0])
            shown=[s&clip for s in shown]
        cad.show(*shown)
        # Embedded Python uses <string> and can inherit System32 as its cwd.
        # Never use the process working directory to locate a design.
        if job=='Off' or is_preview():
            return
        try:
            output=destination(path)
            output.mkdir(exist_ok=True,parents=True)
        except (OSError,RuntimeError,ValueError) as exc:
            print("Export skipped.",exc,"Choose a writable absolute Output folder in 01 Display.")
            return
        from tempfile import TemporaryDirectory
        def write(name,parts,groups=None):
            if not parts: return
            target=output/(name+'.3mf')
            with TemporaryDirectory(dir=output) as tmp:
                raw=Path(tmp)/target.name
                cad.export(parts,str(raw))
                if not raw.is_file(): return
                done=Path(tmp)/'ready.3mf'
                package(raw,done,name,groups or {})
                done.replace(target)
                variant=done.with_name(name+"-H2D.3mf")
                if variant.exists(): variant.replace(output/variant.name)
            print("Saved",target.name, list(parts))
        # Use conservative footprint rectangles, including both wave peaks.
        def arrange(name,blocks,groups=None):
            blocks=[b for b in blocks if b[0]]
            if not blocks: return
            bx,by=map(float,params['Usable XY'])
            for axis in (0,1):
                widths=[b[3] for b in blocks]
                heights=[b[4] for b in blocks]
                dx=sum(widths)+8*(len(blocks)-1) if axis==0 else max(widths)
                dy=sum(heights)+8*(len(blocks)-1) if axis==1 else max(heights)
                if dx>bx or dy>by: continue
                result={}
                cursor=0
                for pieces,x0,y0,w,h in blocks:
                    x=(cursor if axis==0 else (dx-w)/2)-x0
                    y=(cursor if axis==1 else (dy-h)/2)-y0
                    for label,piece in pieces.items():
                        result[label]=piece.translate([x,y,0])
                    cursor+=(h if axis else w)+8
                write(name,result,groups)
                return
            print("Layout skipped",name,"exceeds Usable XY. Use separate files.")
        bows={}
        if want_bow:
            bows={"Bow half A":half,"Bow half B":half.translate([0,32*scale,0])}
            write("bow-pair",bows)
        if job in ("All","Ribbons") and strips_3mf:
            if params['Individual spares']:
                for label,part in strip_set.items():
                    write(label,{label:part.color(white)})
            write("ribbons-all",strips_3mf)
        trays=[]
        if job in ("Inserts","All"):
            for up,label in [(False,"lower"),(True,"upper")]:
                part={label.title()+" insert":insert(up).color("White")}
                write("insert-"+label,part)
                trays.append((part,-ix/2,-iy/2,ix,iy))
        if want_lid:
            cap=printable(lid)
            write('gift-box-lid',cap,{'Lid':list(cap)})
        if want_base:
            if vase:
                write('gift-box-vase',{'Solid spiral blank':body(True).color(red)})
            else:
                shell=printable(base)
                write('gift-box-base',shell,{'Base with inlay':list(shell)})
        if job=="All" and params['Combined layouts']:
            if not vase:
                w=W+2*amp
                h=H+2*amp
                d=skirt+gap
                arrange('01-shells',[(shell,-w/2,-h/2,w,h),(cap,-w/2-d,-h/2-d,w+2*d,h+2*d)],
                        {'Base with inlay':list(shell),'Lid':list(cap)})
            arrange('02-inserts',trays)
            sy=(long_len if base_side else 0)+(short_len if lid_side else 0)+4
            arrange('03-decorations',[(strips_3mf,0,0,4*(band+4),sy),
                                      (bows,-34*scale,-2*scale,68*scale,63*scale)])
        print('F6 destination:',output)

    try:
        run()
    except OSError as exc:
        print("File operation failed.",exc,"Check the Output folder and file permissions.")


build(params)
