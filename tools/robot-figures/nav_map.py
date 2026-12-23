"""The 'ros_nav' clip (make_clip.py): the map on the laptop's screen, drawn from the scene itself, frame by frame
(OUT/screen/####.png). It is the costmap Nav2 makes from what the LiDAR (16-19 cm up) sees: the two walls and the
bottle (the mug and the notebook are lower, so they are not; the laptop was not on the desk when the map was made). Over it: the goal, the planned path as it is drawn, and
smabo's place and heading. The map is square to the desk; its top is the far wall (-x), nearest to the way the camera looks.
make_clip.py runs it on the saved clip_ros_nav.blend:
  Blender -b .work/clip_ros_nav/clip_ros_nav.blend --python nav_map.py
"""
import bpy,math,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector
MAGICK='/opt/homebrew/bin/magick'
HERE=os.path.dirname(os.path.abspath(__file__))
sc=bpy.data.scenes['3D']; OUT=os.path.dirname(bpy.data.filepath); END=sc.frame_end
EN=bpy.data.filepath.endswith('_en.blend'); SUF='_en' if EN else ''   # the English movie: smabo-ros's English page and words
def L(ja,en): return en if EN else ja
SCR=OUT+'/screen'+SUF; os.makedirs(SCR,exist_ok=True)
PAGE=f'{HERE}/intro_screens/screen_nav_{L("ja","en")}.png'
# where the map goes on the page (its display area), and how the desk is laid on it
X0,Y0,W,H=436,128,742,600
sc.frame_set(1)
UP=Vector((-1,0)); RIGHT=Vector((0,1))   # square to the desk, the far wall at the top
CEN=Vector((-.27,.17)); S=420   # the middle of the map on the desk (the path comes in the lower half, the part of the screen the camera sees), and pixels a metre
def px(p):
    d=Vector(p[:2])-CEN; return (X0+W/2+d.dot(RIGHT)*S, Y0+H/2-d.dot(UP)*S)
def pts(ps): return ' '.join(f'{x:.1f},{y:.1f}' for x,y in map(px,ps))
# the costmap as smabo-ros's Nav2 makes it (smabo_navigation/config/nav2_params.yaml): 5 cm cells, robot_radius 0.12,
# inflation_radius 0.30. A cell with an obstacle in it is lethal (purple), within the robot's radius of one inscribed
# (cyan), out to the inflation radius pink fading to lavender; the free space white, what was never seen dark.
# Colours from smabo-ros's own map (intro_screens/nav.gif). What the LiDAR sees: the walls and the bottle.
RES,ROBOT,INFL=.05,.12,.30
bottle=bpy.data.objects['ペットボトル'].matrix_world.translation.xy; BR=.0325
import numpy as np
cx=np.arange(-.75,.7,RES)+RES/2; X,Y=np.meshgrid(cx,cx,indexing='ij')   # cell middles: the desk, and one row of cells for the walls
def seg_d(ax,ay,bx_,by_):
    vx,vy=bx_-ax,by_-ay; t_=np.clip(((X-ax)*vx+(Y-ay)*vy)/(vx*vx+vy*vy),0,1); return np.hypot(X-ax-t_*vx,Y-ay-t_*vy)
d=np.minimum.reduce([seg_d(-.7,-.7,-.7,.7),seg_d(-.7,-.7,.7,-.7),np.maximum(np.hypot(X-bottle.x,Y-bottle.y)-BR,0)])
d=np.maximum(d-RES/2,0)   # from the cell's own edge: the cells the obstacle is in are lethal
def mix(a,b,t): return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
draw=['-fill','#1a1b17','-draw',f'rectangle {X0},{Y0} {X0+W},{Y0+H}']
for i in range(len(cx)):
    for j in range(len(cx)):
        v=d[i,j]
        if v<=1e-6: c=(151,53,174)
        elif v<=ROBOT: c=(103,254,253)
        elif v<=INFL: c=mix((251,120,161),(227,165,219),(v-ROBOT)/(INFL-ROBOT))
        else: c=(246,246,246)
        a,b=px((cx[i]-RES/2,cx[j]-RES/2)),px((cx[i]+RES/2,cx[j]+RES/2))
        draw+=['-fill','#%02x%02x%02x'%c,'-draw',f'rectangle {min(a[0],b[0]):.1f},{min(a[1],b[1]):.1f} {max(a[0],b[0]):.1f},{max(a[1],b[1]):.1f}']
draw+=['-stroke','rgb(198,202,207)','-strokewidth','1.5']   # the grid, every 10 cm
for k in range(-7,8):
    a=k/10; draw+=['-draw','line '+pts([(a,-.7),(a,.7)]),'-draw','line '+pts([(-.7,a),(.7,a)])]
# the left panel as smabo-ros shows it while navigating (web/src/tabs/nav/ModePanels.tsx, NavPanel): the Navigation
# sub-tab chosen, the status line, the message nav_manager.py sends, the map in use and the Stop button. Made from the
# SLAM screenshot: its parts are moved about and the words written in.
W3='/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc'; W6='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
BG='rgb(36,34,30)'; MAP='map_20261219_1642'
def text(x,y,s,size,col,font=W3): return ['-font',font,'-pointsize',str(size),'-fill',col,'-annotate',f'+{x}+{y}',s]
page=OUT+f'/screen_page{SUF}.png'
NAV_X=L(199,208); STOP=L('56x34+25+395','58x34+25+390'); ARROW=L('14x16+141+263','14x16+159+260')   # where the English page has them
subprocess.run([MAGICK,PAGE,
    # the tabs: the SLAM cell (active, underlined) and the Navigation cell swap places, then get their words back
    '(',PAGE,'-crop','144x32+28+138','+repage',')','-geometry','+172+138','-composite',
    '(',PAGE,'-crop','144x32+172+138','+repage',')','-geometry','+28+138','-composite',
    '-fill',BG,'-draw','rectangle 40,143 160,163','-draw','rectangle 184,143 304,163',
    *text(83,159,'SLAM',13,'rgb(150,148,144)',W6),*text(NAV_X,159,L('ナビゲーション','Navigation'),13,'rgb(240,140,70)',W6),
    # the status line and nav_manager's message
    '-fill',BG,'-draw','rectangle 52,187 312,208',*text(56,203,L(f'ナビゲーション: {MAP}',f'Navigation: on {MAP}'),13,'rgb(236,234,230)'),
    '-fill',BG,'-draw','rectangle 24,334 322,354',*text(27,348,f"navigating on '{MAP}' (AMCL)",10.5,'rgb(148,146,142)'),
    # below: the map heading, the map in use (the select, disabled while navigating) and Stop
    '(',PAGE,'-crop',STOP,'+repage','-write','mpr:stop','+delete',')',
    '-fill',BG,'-draw','rectangle 22,362 324,640',*text(27,382,L('地図','Map'),13,'rgb(244,242,238)',W6),
    '-fill','none','-stroke','rgb(48,46,42)','-strokewidth','1','-draw','roundrectangle 27,394 318,424 6,6','-stroke','none',
    *text(37,413,f'{MAP} · 2026/12/19 16:42:31',11,'rgb(120,118,114)'),
    '(',PAGE,'-crop',ARROW,'+repage',')','-geometry','+296+401','-composite',
    'mpr:stop','-geometry','+25+436','-composite',
    page],check=True)
PAGE=page
base=OUT+f'/screen_base{SUF}.png'
subprocess.run([MAGICK,PAGE,'-region',f'{W}x{H}+{X0}+{Y0}','-fill','#1a1b17','-colorize','100','+region',*draw,'(',PAGE,'-crop',f'1280x{760-Y0-H}+0+{Y0+H}','+repage',')','-geometry',f'+0+{Y0+H}','-composite','-crop','1280x760+0+0',base],check=True)   # the map stays inside its display area
# thick lines: the screen is small in the movie
# the goal, the path as it is drawn (frames 30-52, as in the 3D), and smabo, each frame
goal=bpy.data.objects['ゴールの印'].matrix_world.translation.xy
cu=bpy.data.objects['計画した経路']; path=[(cu.matrix_world@Vector(p.co[:3])).xy for p in cu.data.splines[0].points]
BODY=bpy.data.objects['本体']; poses=[]
for f in range(1,END+1):
    sc.frame_set(f); m=BODY.matrix_world; poses.append((m.translation.xy.copy(),m.to_euler().z))
def frame(f):
    p,yaw=poses[f-1]; d=[]
    if f>=14:   # the goal, a green ring with its heading
        gx,gy=px(goal); d+=['-stroke','#18b35a','-strokewidth','6','-fill','none','-draw',f'circle {gx:.1f},{gy:.1f} {gx+11:.1f},{gy:.1f}']
    if f>=30:
        n=max(2,round(len(path)*min(1,(f-30)/22)))
        d+=['-stroke','#1e88e5','-strokewidth','7','-fill','none','-draw','polyline '+pts(path[:n])]
    x,y=px(p); h=px(p+Vector((math.cos(yaw),math.sin(yaw)))*ROBOT)   # smabo as Nav2 sees it: robot_radius, and which way it faces
    d+=['-stroke','#2b2f36','-strokewidth','6','-fill','none','-draw',f'circle {x:.1f},{y:.1f} {x+ROBOT*S:.1f},{y:.1f}',
        '-draw',f'line {x:.1f},{y:.1f} {h[0]:.1f},{h[1]:.1f}']
    subprocess.run([MAGICK,base,*d,f'{SCR}/{f:04d}.png'],check=True)
with ThreadPoolExecutor(8) as ex: list(ex.map(frame,range(1,END+1)))
print('nav map',END,'frames to',SCR)
