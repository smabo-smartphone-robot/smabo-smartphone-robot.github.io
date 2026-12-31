"""Render smabo from its CAD parts in Blender: one picture per notice (make.sh).

Units m; x forward (phone side), y left, z up; origin at the bottom centre of the base.
The parts come from smabo-hardware (export_parts.py). Not in its STEP files, so drawn
here from the photos of the guides: phone, eyes, wheels, motors, caster ball, LD19.
"""
import bpy,math,json,sys,os
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
OUT=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,rough=.55,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Alpha'].default_value=alpha
    return m
WHITE=mat('w',(.82,.82,.8)); DARK=mat('d',(.012,.012,.014),.5); YEL=mat('y',(.85,.52,.01),.45); SCR=mat('s',(.012,.014,.018),.35); EDGE=mat('e',(.03,.03,.035),.4)
def lit(n,c):
    m=mat(n,c,.6); return m
EW,EB,ED,EP=lit('ew',(.9,.9,.9)),lit('eb',(.08,.3,.62)),lit('ed',(.02,.09,.25)),lit('ep',(.004,.004,.006))
def box(s,loc,m,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4
    o.data.materials.append(m); return o
def disc(r,x,y,z,m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.0004,location=(x,y,z),rotation=(0,math.pi/2,0),vertices=64); bpy.context.object.data.materials.append(m)

ST=OUT+'/step/'
F=Matrix(((-.001,0,0,.05),(0,-.001,0,.05),(0,0,.001,0),(0,0,0,1)))
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    o.data.use_auto_smooth=True; o.data.auto_smooth_angle=math.radians(28)
def part(n,m=WHITE,pre=None):
    before=set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=ST+n+'.stl'); o=(set(bpy.data.objects)-before).pop()
    if max(o.dimensions)<1: o.data.transform(Matrix.Scale(1000,4))
    if pre: o.data.transform(pre)
    o.data.transform(F); o.matrix_world=Matrix.Identity(4); o.data.materials.clear(); o.data.materials.append(m); o.name=n; smooth(o); return o
T_=Matrix.Translation; RX=lambda d:Matrix.Rotation(math.radians(d),4,'X')
for n in('../guides/base/base__1','../guides/base/base__2','../guides/base/base__3','../guides/base/base__4','main__cover_back_bread_board__1','main__cover_smartphone_base__1','main__smartphone_long_width_75_height_11__1','main__smartphone_long_width_75_height_11__2','main__smartphone_short_width_37_height_11__1','main__smartphone_short_width_37_height_11__2'): part(n)
def cyl(r,d,loc,m,rot=(math.pi/2,0,0),v=96,bev=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v); o=bpy.context.object; o.data.materials.append(m); smooth(o)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'
    return o
# phone: 160 x 77 x 10 in its case, round corners, in the holders
def rrect(w,h,r,x0,x1,m):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=(x1-x0)/2; s=c.splines.new('POLY'); P=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(13):
            a=math.radians(a0+90*k/12); P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    s.points.add(len(P)-1); s.use_cyclic_u=True
    for q,p in zip(s.points,P): q.co=(*p,0,1)
    o=bpy.data.objects.new('ph',c); sc.collection.objects.link(o); o.rotation_euler=(math.pi/2,0,math.pi/2); o.location=((x0+x1)/2,0,.05); c.materials.append(m); return o
CASE=mat('case',(.10,.065,.045),.3)
rrect(.154,.074,.011,.0535,.0635,CASE); rrect(.148,.068,.009,.0630,.0638,SCR)
for y in(-.036,.036):
    disc(.0235,.0640,y,.05,EW); disc(.0155,.0643,y+.002,.049,EB); disc(.0095,.0646,y+.002,.049,EP); disc(.0042,.0649,y-.001,.054,EW)
# the wheels' side
MY=mat('motor',(.80,.55,.03),.5); BLU=mat('blu',(.03,.07,.3),.4)
wheels=[part('main__'+n+'__1') for n in('DG1D-E_bottom','DG01D-E_stopper2_LR','DG01D-E_stopper1_L','DG01D-E_stopper1_R','dc_motor_caster')]
wheels.pop(0)   # the bottom plate stays solid: it is the robot's floor
for s in(1,-1):
    wheels.append(box((.0421,.0187,.0223),(-.010,s*.039,-.019),MY,.001))
    yo=s*.064; X,Z=-.021,-.019
    # tyre with treads
    wheels.append(cyl(.0292,.026,(X,yo,Z),DARK,bev=.003))
    for row,ph in((-.0075,0),(.0075,.5)):
        for k in range(22):
            a=(k+ph)*2*math.pi/22; o=box((.0058,.0125,.0016),(X+.0295*math.cos(a),yo+row,Z+.0295*math.sin(a)),DARK,.0005); o.rotation_euler=(0,math.pi/2-a,s*0.0); wheels.append(o)
    out=yo+s*.013
    wheels.append(cyl(.0215,.0012,(X,out-s*.0003,Z),YEL,bev=.0004)); wheels.append(cyl(.0186,.0012,(X,out+s*.0001,Z),DARK))
    wheels.append(cyl(.0062,.004,(X,out+s*.0003,Z),YEL,bev=.0006))
    for k in range(5):
        a=2*math.pi*k/5+.3; o=box((.0140,.0022,.0052),(X+.0118*math.cos(a),out+s*.0006,Z+.0118*math.sin(a)),YEL,.0005); o.rotation_euler=(0,-a,0); wheels.append(o)
wheels.append(cyl(.009,.005,(.041,0,-.0415),BLU,rot=(0,0,0))); 
bpy.ops.mesh.primitive_uv_sphere_add(radius=.005,location=(.041,0,-.044)); bpy.context.object.data.materials.append(BLU); wheels.append(bpy.context.object)
# the arm, turned at its joints (heights of the joints: the joint axes in smabo-ros)
SERVO=mat('servo',(.03,.12,.42),.35)
def sbox(size,at):   # in the STEP's mm
    return box([v/1000 for v in size],tuple(F@Vector(at)),SERVO,.0006)
A=lambda n,dz=0,b=1: part(f'arm__{n}__{b}',pre=T_((0,0,dz)))
base=[A('sg90_1_L'),A('sg90_1_R')]
link1=[A('sg90_2'),A('sg90_3_concave'),A('sg90_3_convex'),sbox((12.2,22.7,22.5),(40,47.4,137))]
link2=[A('sg90_4_concave',-1),A('sg90_4_convex',-1),sbox((12.2,22.7,22.5),(40,48.4,188.5))]
link3=[A('sg90_5_concave',-1),A('sg90_5_convex',-1),A('sg90_5_hand',-1),sbox((22.7,22.5,12.2),(44.65,49.5,236.45))]
def turn(deg,z): return T_((.01,0,z))@Matrix.Rotation(math.radians(deg),4,'Y')@T_((-.01,0,-z))
bpy.context.view_layer.update()
J2,J3=20,55
R2,R3=turn(J2,.1415),turn(J3,.193)
for o in link2: o.matrix_world=R2@o.matrix_world
for o in link3: o.matrix_world=R2@R3@o.matrix_world
arm=base+link1+link2+link3
# plain covers where nothing is mounted: two half_wall_plate per hole (inside z<0, outside z>0)
def halves(pre): return [part(f'pad__half_wall_plate__{k}',pre=pre) for k in (1,2)]
lid=halves(T_((0,0,100)))
sideL=halves(T_((0,0,0))@RX(90)); sideR=halves(T_((0,100,100))@RX(-90))
mount=[part(f'main__{n}__1') for n in('ld19_base','ld19_stopper1','ld19_stopper2')]
LB=mat('lb',(.016,.016,.018),.38)
lidar=[box((.038,.038,.0205),(0,0,.105+.01025),LB,.004),cyl(.0170,.0035,(0,0,.1270),LB,rot=(0,0,0)),cyl(.0183,.0115,(0,0,.1344),LB,rot=(0,0,0),bev=.0018)]
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
def area(loc,p,s):
    l=bpy.data.lights.new('a','AREA'); l.energy=p; l.size=s; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector((0,0,.05))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((.5,-.5,.9),9,.6); area((.6,.8,.4),5,.8); area((-.6,.1,.7),5,.5)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('N','64')); sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=32; sc.render.film_transparent=True
sc.render.resolution_x,sc.render.resolution_y=900,720; sc.view_settings.view_transform='Standard'

# ── the three pictures: what each notice tells, drawn on the robot ──
G=dict(wheels=wheels,arm=arm,lidar=lidar+mount,lid=lid,sides=sideL+sideR)
p3=tuple(R2@Vector((.01,.030,.193)))
arc=[(.01+.088*math.sin(math.radians(a)),.030,.1415+.088*math.cos(math.radians(a))) for a in range(-90,91,6)]
VIEWS=dict(
 wheel=dict(cam=(.50,.10,.06),at=(0,0,.021),lens=74,show=('wheels','lid','sides'),
   pts=dict(l=(-.021,.064,-.049),r=(-.021,-.064,-.049),c=(-.021,.078,-.019),e=(-.021,.078,-.049))),
 joint=dict(cam=(.36,.74,.30),at=(.006,0,.112),lens=82,show=('arm','sides'),pts=dict(arc=arc,j1=(.01,.030,.105),j2=(.01,.030,.1415),j3=p3)),
 sensor=dict(cam=(.40,.30,.52),at=(.022,.012,.055),lens=82,show=('wheels','sides','lidar'),
   pts=dict(o=(0,0,.141),x=(.105,0,.141),y=(0,.095,.141))),
 top=dict(cam=(0,0,1),at=(0,0,0),rot=(0,0,-math.pi/2),ortho=.24,show=('wheels','sides','lidar'),
   pts=dict(o=(0,0,.15),x=(.1,0,.15),y=(0,.1,.15),wl=(-.021,.064,.15),wr=(-.021,-.064,.15),c=(.041,0,.15))),
 overview=dict(cam=(.52,.42,.34),at=(.01,0,.075),lens=62,show=('wheels','sides','lidar'),pts=dict(o=(0,0,0))),
 armside=dict(cam=(0,-1,.125),at=(0,0,.125),ortho=.32,show=('arm','sides'),
   pts=dict(o=(0,-.06,0),j1=(.01,-.06,.105),j2=(.01,-.06,.1415),j3=tuple(R2@Vector((.01,-.06,.193))),tip=tuple(R2@R3@Vector((.0225,-.06,.26045))),
     j2a=tuple(R2@Vector((.01,-.06,.1415))))))
SEL=os.environ.get('VIEWS'); VIEWS={k:v for k,v in VIEWS.items() if not SEL or k in SEL.split(',')}
out={}
for name,v in VIEWS.items():
    cam.location=v['cam']; cam.rotation_euler=v.get('rot') or (Vector(v['at'])-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO' if 'ortho' in v else 'PERSP'
    if 'ortho' in v: cam.data.ortho_scale=v['ortho']
    else: cam.data.lens=v['lens']
    for g,obs in G.items():
        for o in obs: o.hide_render=g not in v['show']
    bpy.context.view_layer.update()
    def pr(p): c=w2c(sc,cam,Vector(p)); return (c.x,1-c.y)
    out[name]={k:[pr(q) for q in p] if isinstance(p,list) else pr(p) for k,p in v['pts'].items()}
    sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
json.dump(out,open(OUT+'/'+os.environ.get('PTS','pts.json'),'w'))
