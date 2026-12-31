"""Each guide's finished smabo, in Blender: a picture (g_<guide>.png) and a 3D file (g_<guide>.glb).

Every printed part of a guide comes from its assembly STEP (export_guides.py -> .work/guides/<guide>/).
Bought parts are not in the STEP files. Where the maker gives a 3D model, it is used (fetch_vendor.sh, export_vendor.py):
  TT motor, PCA9685   Adafruit_CAD_Parts 3777, 815 (MIT; the notice goes with the glb files)
The rest are drawn from their makers' drawings (see each function and the README's table):
  DG01D-E (SparkFun), SG90 (Akizuki), ESP32-DevKitC (Espressif), SAD-101 (Sunhayato).
  LD19, the phone, tyres and caster as in render_parts.py.
The boards follow the guides' photo of the back (mcu-assembly-points.jpg), held where their stoppers are;
sizes are close, not exact. Wires, the battery box inside and the servos hidden inside the parts are not drawn.
The holes no part uses are closed with two half_wall_plate each, only where they can go in (not under the arm or the LiDAR,
not on the sides that carry the hands).
Units m; x forward (phone side), y left, z up. Run: make.sh, or
  Blender -b --factory-startup -P render_guides.py -- .work   (env N: samples, GUIDES: some guides)
"""
import bpy,math,os,sys,glob
from mathutils import Vector,Matrix
OUT=sys.argv[sys.argv.index('--')+1]; GS=OUT+'/guides/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,rough=.55,metal=0):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
WHITE=mat('w',(.82,.82,.8)); DARK=mat('d',(.012,.012,.014),.5); YEL=mat('y',(.85,.52,.01),.45); SCR=mat('s',(.012,.014,.018),.35)
EW,EB,EP=mat('ew',(.9,.9,.9),.6),mat('eb',(.08,.3,.62),.6),mat('ep',(.004,.004,.006),.6)
CASE=mat('case',(.10,.065,.045),.3); TTY=mat('tt',(.85,.62,.05),.45); CAN=mat('can',(.62,.63,.65),.3,.8)
DGB=mat('dg',(.05,.18,.55),.45); DGL=mat('dgl',(.22,.55,.85),.45); DGD=mat('dgd',(.1,.3,.55),.45); PCB=mat('pcb',(.02,.25,.12),.5); SERVO=mat('servo',(.03,.12,.42),.35); BLU=mat('blu',(.03,.07,.3),.4); LB=mat('lb',(.016,.016,.018),.38)
F=Matrix(((-.001,0,0,.05),(0,-.001,0,.05),(0,0,.001,0),(0,0,0,1)))   # the STEP's mm -> m, turned to face +x
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    o.data.use_auto_smooth=True; o.data.auto_smooth_angle=math.radians(28)
def bev(o,w):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=4; b.limit_method='ANGLE'
def box(s,loc,m,b=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if b: bev(o,b)
    o.data.materials.append(m); return o
def mbox(s,c,m,b=.0006):   # size and centre in the STEP's mm
    return box([v/1000 for v in s],tuple(F@Vector(c)),m,b)
def cyl(r,d,loc,m,rot=(math.pi/2,0,0),v=64,b=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v); o=bpy.context.object; o.data.materials.append(m); smooth(o)
    if b: bev(o,b)
    return o
def mcyl(r,d,c,m,axis='Y',b=0):   # in mm; axis of the STEP
    rot={'X':(0,math.pi/2,0),'Y':(math.pi/2,0,0),'Z':(0,0,0)}[axis]
    return cyl(r/1000,d/1000,tuple(F@Vector(c)),m,rot,b=b/1000)
def disc(r,x,y,z,m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.0004,location=(x,y,z),rotation=(0,math.pi/2,0),vertices=64); bpy.context.object.data.materials.append(m); return bpy.context.object
def part(g,n,pre=None):
    before=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f'{GS}{g}/{n}.stl' if g else f'{OUT}/step/{n}.stl'); o=(set(bpy.data.objects)-before).pop()
    if max(o.dimensions)<1: o.data.transform(Matrix.Scale(1000,4))
    if pre: o.data.transform(pre)
    o.data.transform(F); o.matrix_world=Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(WHITE); o.name=f'{g}:{n}'; o['stl']=1; smooth(o); return o
def rrect(w,h,r,x0,x1,m):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=(x1-x0)/2; s=c.splines.new('POLY'); P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(13):
            a=math.radians(a0+90*k/12); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    s.points.add(len(P)-1); s.use_cyclic_u=True
    for q,p in zip(s.points,P): q.co=(*p,0,1)
    o=bpy.data.objects.new('ph',c); sc.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,math.pi/2); o.location=((x0+x1)/2,0,.05); c.materials.append(m); return o
def phone():   # 160 x 77 x 10 in its case, in the holders, with the eyes
    o=[rrect(.154,.074,.011,.0535,.0635,CASE),rrect(.148,.068,.009,.0630,.0638,SCR)]
    for y in(-.036,.036):
        o+=[disc(.0235,.0640,y,.05,EW),disc(.0155,.0643,y+.002,.049,EB),disc(.0095,.0646,y+.002,.049,EP),disc(.0042,.0649,y-.001,.054,EW)]
    return o
def tyres(X,Z,R=32.5,W=26):   # 65 x 26 mm tyres with treads and yellow wheels; axle at X, Z (mm); outside the body
    o_=[]; x,z=(F@Vector((X,0,Z))).x,Z/1000; r=R/1000; k=r/.0292
    for s in(1,-1):
        yo=s*(.050+.001+W/2000)
        o_.append(cyl(r,W/1000,(x,yo,z),DARK,b=.003))
        for row,ph in((-.0075,0),(.0075,.5)):
            for i in range(22):
                a=(i+ph)*2*math.pi/22; o=box((.0058,.0125,.0016),(x+(r+.0003)*math.cos(a),yo+row,z+(r+.0003)*math.sin(a)),DARK,.0005); o.rotation_euler=(0,math.pi/2-a,0); o_.append(o)
        out=yo+s*W/2000
        o_+=[cyl(.0215*k,.0012,(x,out-s*.0003,z),YEL,b=.0004),cyl(.0186*k,.0012,(x,out+s*.0001,z),DARK),cyl(.0062,.004,(x,out+s*.0003,z),YEL,b=.0006)]
        for i in range(5):
            a=2*math.pi*i/5+.3; o=box((.0140*k,.0022,.0052),(x+.0118*k*math.cos(a),out+s*.0006,z+.0118*k*math.sin(a)),YEL,.0005); o.rotation_euler=(0,-a,0); o_.append(o)
    return o_
def caster(bottom):   # どこでもキャスターS under dc_motor_caster (X 0-18, Y 41-59, down to z -39), to the floor
    h=-39-bottom
    return [mcyl(8,h-5,(9,50,-39-(h-5)/2),BLU,'Z'),
            (bpy.ops.mesh.primitive_uv_sphere_add(radius=.005,location=tuple(F@Vector((9,50,bottom+5)))),bpy.context.object.data.materials.append(BLU),bpy.context.object)[2]]
def lidar():   # LD19 on ld19_base (z 105)
    return [box((.038,.038,.0205),(0,0,.105+.01025),LB,.004),cyl(.0170,.0035,(0,0,.1270),LB,rot=(0,0,0)),cyl(.0183,.0115,(0,0,.1344),LB,rot=(0,0,0),b=.0018)]
def pcb_on_back(y0,y1,z0,z1,x,m,t=1.6):   # a board standing on the back, facing out (+X in the STEP)
    return mbox((t,y1-y0,z1-z0),(x+t/2,(y0+y1)/2,(z0+z1)/2),m,.0003)
# ── bought parts ──
IVORY=mat('ivory',(.86,.84,.78),.6); BLK=mat('blk',(.03,.03,.035),.5); PCBB=mat('pcbb',(.02,.02,.025),.45); MOD=mat('mod',(.7,.71,.72),.3,.7)
BLUEPCB=mat('bluepcb',(.03,.12,.5),.45); REDPCB=mat('redpcb',(.6,.05,.04),.45); PIN=mat('pin',(.75,.6,.1),.3,.8); TERM=mat('term',(.05,.45,.2),.5)
HOLE=mat('hole',(.25,.25,.26),.6); RAILR=mat('railr',(.7,.08,.06),.5); RAILB=mat('railb',(.05,.15,.6),.5); CHIPC=mat('chipc',(.55,.45,.3),.5); CREAM=mat('cream',(.93,.9,.82),.5)
V=OUT+'/vendor/'
def M4(rows):   # a placement in the STEP's mm: rows of (x, y, z, offset)
    return Matrix([list(r) for r in rows]+[[0,0,0,1]])
def vpart(model,n,M,m):   # one solid of a maker's model (fetch_vendor.sh, export_vendor.py)
    before=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f'{V}{model}/{n}.stl'); o=(set(bpy.data.objects)-before).pop()
    # export_vendor.py writes mm; Blender reads the numbers as they are, so no scaling here
    o.data.transform(M); o.data.transform(F); o.matrix_world=Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(m); o.name=f'{model}:{n}'; o['stl']=1; smooth(o); return o
def vmodel(model,M,colour):
    import json
    return [vpart(model,p['name'],M,colour(p)) for p in json.load(open(f'{V}{model}/parts.json'))]
def tt_motor(left):
    """TT motor: Adafruit's model (3777, MIT). Its shaft at the origin along y, the gearbox end (with the tab) at z 16,
    22.4 wide along x. Here the tab end is at the back (X 90), the shaft at X 74, z -16.2, under the floor (z -5)."""
    M=M4([(0,0,1,74),(0,1,0,11.3),(-1,0,0,-16.2)]) if left else M4([(0,0,1,74),(0,-1,0,88.7),(1,0,0,-16.2)])
    C={'v10':TTY,'v005':TTY,'v001':CREAM,'v002':BLK,'v003':CAN,'v004':CAN,'v006':PIN,'v007':PIN}
    return vmodel('adafruit_3777_tt_motor',M,lambda p:C.get(p['label'].split()[-1],TTY)),74,-16.2
def pca9685(where):
    """PCA9685 board: Adafruit's model (815, MIT): 62.2 x 25.4, the servo headers along y<1.3, the terminal block at y 11-19.
    On the back (headers up, as in the photo), or lying on the top (the arm guide): in the stoppers' slots at
    z 113-115.5, Y 15.5-77.8, X 69.5-96, above sg90_1 (its top at z 105), the headers to the back."""
    M=M4([(0,0,1,99),(-1,0,0,68.4),(0,-1,0,21.9)]) if where=='back' else M4([(0,-1,0,88.95),(1,0,0,17.5),(0,0,1,113)])
    def colour(p):
        b=p['bounds']; k=p['kind']
        if k=='Board': return BLUEPCB
        if k.startswith('TERM'): return TERM
        if k.startswith('3X'): return PIN if (b[1]-b[0])<1.2 and (b[3]-b[2])<1.2 else BLK
        if '0805' in k: return CHIPC
        return BLK
    return vmodel('adafruit_815_pca9685',M,colour)
def dg_motor(left):
    """DG01D-E from SparkFun's datasheet drawing (all of it blue, as the datasheet says), along X from the encoder end:
      end cap with the encoder board inside  0-6.4,   19.2 high and round, with a box 17 high on the inner side
                                             (25.79 thick in all)
      motor housing                          6.4-28.8 (22.30), 25.2 high, about 20 thick
      neck with a clip                       28.8-38.5, 22 high, about 18 thick
      gearbox                                38.5-75.15, 22.4 high, 18.75 thick; holes 3.08 x 2 at 41.34,
                                             3.98 at 50.34; a boss 1.77 high round the shaft
      tab                                    75.15-79.95, 5.0 high, a 2.99 hole
      shaft 5.4 across (3.7 between the flats), 13.81 from the gearbox end (24.81 - 11.00), 8.65 out each side.
    Placed in the stoppers' hollows, so that nothing pokes through them:
      DG01D-E_stopper1: a pocket from X 11 for the end cap (a 20 circle and an 18-high box, Y 1-28, round z -19)
      DG01D-E_stopper2: the gearbox end against X 86 (pocket Y 0-20.5, z -30.5..-7.5), the tab in a slot X 86-91
                        round Y 10.5, z -19
    So the axis is at Y 10.5 (89.5 on the right), z -19, the encoder end at X 10.85 and the shaft at X 72.19."""
    s=1 if left else -1; Yc=10.5 if left else 89.5; X0=86-75.15; z=-19
    o=[mcyl(9.6,6.4,(X0+3.2,Yc,z),DGL,'X'),                                                # the end cap: round part
       mbox((6.4,16,17),(X0+3.2,Yc+s*8,z),DGL,.001),                                       # and its box on the inner side
       mbox((22.3,20,25.2),(X0+6.4+11.15,Yc,z),DGL,.002),                                  # motor housing
       mbox((9.7,18,22),(X0+28.8+4.85,Yc,z),DGL,.001),                                     # neck
       mbox((36.65,18.75,22.4),(X0+38.5+18.325,Yc,z),DGL,.0015),                           # gearbox
       mbox((4.8,3,5),(X0+75.15+2.4,Yc,z),DGL,.0006),                                      # tab
       mbox((1.5,1,3.7),(X0+33.6,Yc-s*9.4,z),DGL,.0003)]                                   # the clip, on the outer side
    for x,dz,r in((41.34,7.2,1.54),(41.34,-7.2,1.54),(50.34,0,1.99),(77.55,0,1.5)): o.append(mcyl(r,19.2 if x<70 else 3.2,(X0+x,Yc,z+dz),HOLE,'Y'))
    for x,dz in((55.9,-9.9),(72.4,8.1),(48,9.5),(73,-9.5)): o.append(mcyl(1.1,19.1,(X0+x,Yc,z+dz),DGD,'Y'))   # screws
    xs=X0+61.34
    o.append(mcyl(4,18.75+2*1.77,(xs,Yc,z),DGL,'Y'))                                       # the bosses
    o.append(mbox((5.4,18.75+2*8.65,3.7),(xs,Yc,z),DGL,.0012))                             # the shaft, flats up and down
    return o,xs,z
SG_L,SG_T,SG_H=22.8,12.6,22.5   # SG90: Akizuki 22.8 x 12.6 (x 26.7 with the boss); ears 32.2 wide, 2.5 thick
def sg90(c,ax):
    """An SG90 centred at c (mm). ax: the STEP axes of (length, thickness, shaft), e.g. ('Z','X','Y').
    The shaft is 4.5 off the middle along the length (the joint heights of smabo-ros), on the + side."""
    i={'X':0,'Y':1,'Z':2}
    def at(l,t,h):
        p=list(c); p[i[ax[0]]]+=l; p[i[ax[1]]]+=t; p[i[ax[2]]]+=h; return tuple(p)
    def size(l,t,h):
        s=[0,0,0]; s[i[ax[0]]]=l; s[i[ax[1]]]=t; s[i[ax[2]]]=h; return tuple(s)
    o=[mbox(size(SG_L,SG_T,SG_H),at(0,0,0),SERVO,.0008),
       mbox(size(32.2,SG_T,2.5),at(0,0,4.75),SERVO,.0005),                              # the ears
       mcyl(5.9,4,at(4.5,0,SG_H/2+2),SERVO,ax[2]),                                     # the round top
       mcyl(2.4,3,at(4.5,0,SG_H/2+5.5),CREAM,ax[2])]                                   # the splined shaft
    for e in(-1,1): o.append(mcyl(1,3,at(e*14,0,4.75),BLK,ax[2]))                      # the ears' holes
    return o
def grid(x,ys,zs,m,s=.9):   # holes on a face at X=x: flat squares, all in one mesh (keeps the 3D file small)
    v=[];f=[];h=s/2
    for y in ys:
        for z in zs:
            i=len(v); v+=[tuple(F@Vector((x,y+a,z+b))) for a,b in((-h,-h),(h,-h),(h,h),(-h,h))]; f.append((i,i+1,i+2,i+3))
    me=bpy.data.meshes.new('holes'); me.from_pydata(v,[],f); me.update(); me.materials.append(m)
    o=bpy.data.objects.new('holes',me); bpy.context.collection.objects.link(o); return [o]
def boards(g):
    """The back, as in the guides' photo (mcu-assembly-points.jpg), held where their stoppers are."""
    o=[]; P=2.54
    # SAD-101 breadboard (Sunhayato: 83 x 52 x 9), 6-hole rows (408 holes), between its stoppers
    o.append(pcb_on_back(2,85,41,93,97.5,IVORY,9)); x=106.6; ys=[5+P*k for k in range(31)]
    o+=grid(x,ys,[67+d*(1.6+P*(k+.5)) for d in(-1,1) for k in range(6)],HOLE)
    o.append(mbox((.3,83,2.4),(x,43.5,67),HOLE,0))                                       # the middle groove
    for z0,d in((41,1),(93,-1)):                                                         # the power rails
        o+=grid(x,ys[1:-1],[z0+d*3.6,z0+d*6.1],HOLE)
        o.append(mbox((.3,77,.6),(x,43.5,z0+d*1.6),RAILR if d>0 else RAILB,0)); o.append(mbox((.3,77,.6),(x,43.5,z0+d*8),RAILB if d>0 else RAILR,0))
    # ESP32-DevKitC (Espressif's drawing: 48.2 x 27.9, the module's antenna to 54.4) at the breadboard's left end
    for z in(54.3,79.6):
        o.append(mbox((2.5,48.3,2.5),(108,27.1,z),BLK,.0003))                            # header strips
        o+=[mbox((3.2,.64,.64),(108,3.9+P*k+1.27,z),PIN,0) for k in range(19)]
    o.append(pcb_on_back(3,51.2,53,80.9,109.3,PCBB))
    o.append(mbox((3.1,25.5,18),(110.9+1.55,44.65,67),PCBB,.0003))                       # ESP32-WROOM module
    o.append(mbox((.9,17.6,16),(114,40.8,67),MOD,.0004))                                  # its shield
    for z in(61,73): o.append(mbox((3.2,7.4,9),(110.9+1.6,6.6,z),MOD,.0008))              # two USB-C, as in the photo
    for z in(57,77): o.append(mbox((1.6,3.5,3),(110.9+.8,14,z),MOD,.0003))                # EN / BOOT buttons
    # mini breadboard (black, 170 holes), taped to mini_bread_board_stand in its L: the back on the plate (X 117.5),
    # the bottom on the lip (z 35)
    o.append(pcb_on_back(65.5,99.5,35,82,117.5,BLK,8.5)); x=126.1
    o+=grid(x,[82.5+d*(1.8+P*(k+.5)) for d in(-1,1) for k in range(5)],[37.5+P*k for k in range(17)],HOLE,.8)
    if g in('mobile','encmobile','nav'):   # TB6612FNG module: red, 2 x 8 pins, on the mini breadboard
        for y in(76.3,88.7): o+=[mbox((3,.64,.64),(127.6,y,39+P*k),PIN,0) for k in range(8)]
        o.append(pcb_on_back(75,90,37,59,129,REDPCB)); o.append(mbox((1,4.4,6.5),(131.1,82.5,48),BLK,.0002))
    if g in('hand','neck'): o+=pca9685('back')
    if g=='arm': o+=pca9685('top')
    return o
PADS=('pad__half_wall_plate__1','pad__half_wall_plate__2'); RX=lambda d:Matrix.Rotation(math.radians(d),4,'X'); T_=Matrix.Translation
def plates(top,sides):   # two half_wall_plate per hole (the second turned 180 degrees): inside z<0, outside z>0 in their STL
    o=[]
    for on,pre in ((top,T_((0,0,100))),(sides,RX(90)),(sides,T_((0,100,100))@RX(-90))):
        if on: o+=[part(None,n,pre) for n in PADS]
    return o
def arm_servos_and_turn(objs):
    """Turn the arm at its joints as in the photo, with its SG90s (the joint heights of smabo-ros)."""
    by={o.name.split(':')[1].rsplit('__',1)[0]:o for o in objs if ':' in o.name}
    T=Matrix.Translation
    for n in('sg90_4_concave','sg90_4_convex','sg90_5_concave','sg90_5_convex','sg90_5_hand'): by[n].matrix_world=T((0,0,-.001))@by[n].matrix_world
    sv=[sg90((40,47.4,137),('Z','X','Y')),sg90((40,48.4,188.5),('Z','X','Y')),[mbox((22.7,22.5,12.2),(44.65,49.5,236.45),SERVO)]]   # the gripper's: a plain box (its turn not known)
    def turn(deg,z): return T((.01,0,z))@Matrix.Rotation(math.radians(deg),4,'Y')@T((-.01,0,-z))
    R2,R3=turn(20,.1415),turn(55,.193)
    for o in [by[n] for n in('sg90_4_concave','sg90_4_convex')]+sv[1]: o.matrix_world=R2@o.matrix_world
    for o in [by[n] for n in('sg90_5_concave','sg90_5_convex','sg90_5_hand')]+sv[2]: o.matrix_world=R2@R3@o.matrix_world
    return sv[0]+sv[1]+sv[2]

G={}
VENDOR_USED={'hand','neck','arm','mobile'}   # TT motor (mobile) and PCA9685 (hand, neck, arm) are Adafruit's models
for g in('base','hand','neck','mobile','arm','encmobile','nav'):
    if os.environ.get('GUIDES') and g not in os.environ['GUIDES'].split(','): continue
    obs=[part(g,os.path.basename(f)[:-4]) for f in sorted(glob.glob(f'{GS}{g}/*.stl'))]
    obs+=phone()
    if g=='arm': obs+=arm_servos_and_turn(obs)
    if g=='mobile':
        for left in(True,False): m,X,Z=tt_motor(left); obs+=m
        obs+=tyres(X,Z); obs+=caster(Z-32.5)
    if g in('encmobile','nav'):
        for left in(True,False): m,X,Z=dg_motor(left); obs+=m
        obs+=tyres(X,Z); obs+=caster(Z-32.5)
    if g=='nav': obs+=lidar()
    if g=='arm':   # its assembly leaves out the smabo-mcu back; the guide builds on it
        obs+=[part('hand',n) for n in('bread_board_stopper__1','bread_board_stopper_bottom_l__1','bread_board_stopper_bottom_r__1','mini_bread_board_stand__1')]
    if g!='base': obs+=boards(g)
    obs+=plates(top=g not in('arm','nav'),sides=g!='hand')   # the arm and LD19 sit on the top; the hands on the sides
    G[g]=obs

cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
def area(loc,p,s):
    l=bpy.data.lights.new('a','AREA'); l.energy=p; l.size=s; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector((0,0,.05))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((.5,-.5,.9),9,.6); area((.6,.8,.4),5,.8); area((-.6,.1,.7),5,.5)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('N','96')); sc.cycles.use_denoising=True; sc.render.film_transparent=True
sc.render.resolution_x,sc.render.resolution_y=900,720; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-.4   # white on a white page

# from the left front, a little above, as in the guides' photos
VIEW=dict(base=((.52,.42,.30),(.012,0,.05),88),hand=((.56,.46,.32),(.012,0,.05),80),neck=((.56,.46,.30),(.012,0,.025),80),
          mobile=((.52,.42,.30),(.012,0,.035),84),arm=((.60,.48,.40),(.012,0,.10),78),encmobile=((.52,.42,.30),(.012,0,.035),84),nav=((.52,.42,.34),(.012,0,.055),82))
for g,obs in G.items():
    for h,o2 in G.items():
        for o in o2: o.hide_render=h!=g
    c,at,lens=VIEW[g]; cam.location=c; cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    sc.render.filepath=f'{OUT}/g_{g}.png'; bpy.ops.render.render(write_still=True)
    if os.environ.get('BACK'):   # a check from the right back, for the boards (not used on the site)
        cam.location=(-c[0],-c[1],c[2]); cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=f'{OUT}/g_{g}_back.png'; bpy.ops.render.render(write_still=True)
    if os.environ.get('NOGLB'): continue
    # the 3D file: the CAD meshes thinned and the bevels made plain, since a web page needs far less
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    dec=[o.modifiers.new('dec','DECIMATE') for o in obs if o.get('stl')]
    for d in dec: d.ratio=.3
    bv=[(m,m.segments) for o in obs for m in o.modifiers if m.type=='BEVEL']
    for m,_ in bv: m.segments=1
    cr='smabo. Includes Adafruit_CAD_Parts (MIT, Copyright (c) 2016 Adafruit Industries); see THIRD_PARTY_NOTICES.txt' if g in VENDOR_USED else ''
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/g_{g}.glb',use_selection=True,export_apply=True,export_copyright=cr)
    for d in dec: d.id_data.modifiers.remove(d)
    for m,s in bv: m.segments=s
