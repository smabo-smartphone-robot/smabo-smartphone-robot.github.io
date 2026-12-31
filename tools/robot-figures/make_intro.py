"""smabo's introduction movie, in Blender: the smartphone goes on, then smabo turns into each guide's robot and moves.

It reads the guides' 3D files (render_guides.py -> .work/g_<guide>.glb), sets them on a desk, adds the motion as
ordinary keyframes and saves .work/intro/smabo_intro.blend, which you can open and edit in Blender:
  scenes        3D (the robot, the desk, the camera) and 動画 (the 3D scene with the captions over it: render this one)
  collections   机と背景 (desk, wall, mug, notebook, pencil), smabo (the body and the phone), 形_<guide> (the parts
                each form adds), カメラ
  captions      text strips in 動画's video editor; retype them there
  controls      empties named in Japanese: 本体 (where the whole robot is), 首, 手_左/右, 車輪_左/右, アーム_関節1-3,
                LiDAR_頭, 目_左/右 (blink), カメラの台 (the camera's slow turn), カメラの的 (where it looks)
  markers       the start of each scene on the timeline
Run:
  Blender -b --factory-startup -P make_intro.py -- .work            build and save the .blend
  Blender -b --factory-startup -P make_intro.py -- .work render     also render the 3D frames (.work/intro/frames3d/)
  (env FRAMES=a-b: only those frames; RES=50: percent size, for a quick look)
  Blender -b .work/intro/smabo_intro.blend -S 動画 -a                then the movie with the captions (smabo_intro.mp4)
  make_intro.sh does all of it, the 3D frames in two runs at once.
  After editing the 3D scene in Blender, render 3D again (its frames), then 動画.
"""
import bpy,math,os,sys
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from intro_common import *
args=sys.argv[sys.argv.index('--')+1:]; W=os.path.abspath(args[0]); RENDER='render' in args
OUT=W+'/intro'; os.makedirs(OUT,exist_ok=True)
sc=new_scene()

# ── the guides' robots, with the moving parts ──
r=robot(W)
ROOT,BODY,core,extras,FC,FR,H=r.ROOT,r.BODY,r.core,r.extras,r.FC,r.FR,r.H
phone,PH,EYES,HANDS,NF,WHEELS,J1,J2,J3,LH=r.phone,r.PH,r.EYES,r.HANDS,r.NF,r.WHEELS,r.J1,r.J2,r.J3,r.LH

# ── the scenes (frames at 24 fps) ──
T=dict(open=1,phone=60,hand=150,neck=226,mobile=302,arm=388,nav=474,end=599); END=689   # each form about 3-3.5 s
# The neck is shown longer (NECK_MORE frames), so it can move as slowly as smabo-mcu's random motion. The scene is
# built on the timeline above, then every key after NECK_CUT moves NECK_MORE later (time_stretch below): the frames
# before the neck and after it stay as they were, so their rendered frames can be kept (renamed) when only the neck changes.
NECK_CUT,NECK_MORE=296,72
sc.frame_start,sc.frame_end=1,END
for n,f in (('はじめ',1),('スマホを取り付ける',T['phone']),('ハンド',T['hand']),('首振り',T['neck']),('移動ロボット',T['mobile']),
            ('ロボットアーム',T['arm']),('ナビゲーション',T['nav']),('おわり',T['end'])): sc.timeline_markers.new(n,frame=f)
START=dict(base=1,hand=T['hand'],neck=T['neck'],mobile=T['mobile'],arm=T['arm'],nav=T['nav'])
STOP=dict(base=T['hand'],hand=T['neck'],neck=T['mobile'],mobile=T['arm'],arm=T['nav'],nav=None)

# measure every part at rest, before the keyframes move anything
KEY={o.name:key(o) for g in FORMS for o in extras[g]}
def away_of(o,dist=.16):   # where a part flies from / to: out from the middle of the body, and up
    c=mid(o); d=Vector((c.x,c.y,(c.z-.05)*.6)); d=d.normalized() if d.length>1e-4 else Vector((0,0,1))
    return (d+Vector((0,0,.6))).normalized()*dist
AWAY={o.name:away_of(o) for g in FORMS for o in extras[g]}
def fly(o,f0,f1,inward):
    a=AWAY[o.name]; s=.05; z=Vector((0,0,0)); one=Vector((1,1,1))
    for f,(loc,scl) in ((f0,(a,one*s) if inward else (z,one)),(f1,(z,one) if inward else (a,one*s))):
        o.delta_location=loc; o.delta_scale=scl; o.keyframe_insert('delta_location',frame=f); o.keyframe_insert('delta_scale',frame=f)
    o.delta_location=z; o.delta_scale=one
for i,g in enumerate(FORMS):
    prev=FORMS[i-1] if i else None; nxt=FORMS[i+1] if i+1<len(FORMS) else None
    pk={KEY[o.name] for o in extras[prev]} if prev else set(); nk={KEY[o.name] for o in extras[nxt]} if nxt else set()
    for j,o in enumerate(extras[g]):
        st=j%6   # a little out of step, so the parts come one after another
        kin=START[g]+4+st; kout=STOP[g]-2+st if STOP[g] else None
        carried_in=KEY[o.name] in pk; carried_out=KEY[o.name] in nk
        show(o,START[g] if (carried_in or g=='base') else kin, (STOP[g] if carried_out else kout+14) if STOP[g] else None)
        if not carried_in and g!='base': fly(o,kin,kin+14,True)
        if STOP[g] and not carried_out: fly(o,kout,kout+14,False)

# the body's height for each form, with a hop between forms
kf(BODY,'location',1,H['base'],2)
for g in FORMS[1:]:
    p=FORMS[FORMS.index(g)-1]; t=START[g]
    kf(BODY,'location',t,H[p],2); kf(BODY,'location',t+10,max(H[p],H[g])+.035,2); kf(BODY,'location',t+24,H[g],2)

# the phone comes from the front and clicks in; then the eyes blink now and then
for f,loc,yaw in ((1,(.22,.06,.09),-25),(T['phone']+4,(.22,.06,.09),-25),(T['phone']+32,(.05,0,0),0),(T['phone']+44,(0,0,0),0)):
    kf(PH,'location',f,Vector(loc)); kf(PH,'rotation_euler',f,Vector((0,0,math.radians(yaw))))
for o in phone: show(o,T['phone']+4,None)
for E in EYES:
    for f in (T['phone']+60,T['hand']+70,T['arm']+80,T['end']+30):
        kf(E,'scale',f,1,2); kf(E,'scale',f+3,.08,2); kf(E,'scale',f+6,1,2)

# ── each form's motion ──
def rot(P,axis,frames_deg,interp='BEZIER'):
    for f,d in frames_deg: kf(P,'rotation_euler',f,math.radians(d),axis,interp)
t=T['hand']+22
for P,sgn in HANDS: rot(P,1,[(t,0),(t+8,-50*sgn),(t+16,10*sgn),(t+24,-50*sgn),(t+32,10*sgn),(t+42,0)])
R=.0325
def drive(g,path):   # path: (frame, x, y, yaw deg) of the body; the wheels turn with the distance
    dist=0; last=None
    for f,x,y,yaw in path:
        kf(BODY,'location',f,x,0); kf(BODY,'location',f,y,1); kf(BODY,'rotation_euler',f,math.radians(yaw),2)
        if last: dist+=math.hypot(x-last[1],y-last[2])*(1 if (x-last[1])*math.cos(math.radians(yaw))+(y-last[2])*math.sin(math.radians(yaw))>=0 else -1)
        for w in WHEELS[g]: kf(w,'rotation_euler',f,dist/R,1)
        last=(f,x,y,yaw)
t=T['mobile']+24
drive('mobile',[(t,0,0,0),(t+24,.10,0,0),(t+30,.10,0,0),(t+54,0,0,0)])
t=T['arm']+22
rot(J1,2,[(t,0),(t+18,40),(t+40,-40),(t+60,0)])
rot(J2,1,[(t,0),(t+14,-25),(t+32,15),(t+60,0)])
rot(J3,1,[(t+5,0),(t+21,30),(t+38,-20),(t+60,0)])
kf(LH,'rotation_euler',T['nav']+20,0,2,'LINEAR'); kf(LH,'rotation_euler',END,math.radians(360*(END-T['nav']-20)/FPS*1.5),2,'LINEAR')
t=T['nav']+34
drive('nav',[(t,0,0,0),(t+22,.06,.02,30),(t+44,.09,.08,75),(t+60,.09,.08,75),(t+90,0,0,0)])


# ── the desk, the walls and things for size; light and camera ──
desk()
cam,RIG,AIM=light_camera(sc)
kf(RIG,'rotation_euler',1,math.radians(-12),2); kf(RIG,'rotation_euler',END,math.radians(18),2)
for f,z,x,s in ((1,.06,0,1),(T['phone'],.06,0,.85),(T['hand']+20,.07,0,.95),(T['neck']+20,.1,0,1),(T['mobile']+20,.07,.03,1.05),(T['arm']+20,.13,0,1.25),
                (T['nav']+20,.1,.04,1.1),(T['end'],.1,.02,1.1),(END,.12,0,1.45)):
    kf(AIM,'location',f,z,2); kf(AIM,'location',f,x,0)
    cam.location=Vector((.62,.5,.3))*s; kf(cam,'location',f,cam.location.copy())
# keep looking at the robot when it drives: the target follows the body's x, y
ca=AIM.constraints.new('COPY_LOCATION'); ca.target=BODY; ca.use_z=False; ca.use_offset=True; ca.influence=.7

def time_stretch():
    """Every key after NECK_CUT moves NECK_MORE frames later. The handles are frozen first, so the curves keep their
    shapes; the camera's slow turn (two keys, from the first frame to the last) is baked frame by frame first, so it
    only pauses during the added frames."""
    fc=next(c for c in RIG.animation_data.action.fcurves if c.data_path=='rotation_euler' and c.array_index==2)
    vals=[(f,fc.evaluate(f)) for f in range(1,END+1)]
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])
    for f,v in vals: kf(RIG,'rotation_euler',f,v,2,'LINEAR')
    for a in bpy.data.actions:
        for c in a.fcurves:
            c.update()
            for k in c.keyframe_points: k.handle_left_type=k.handle_right_type='FREE'
            for k in c.keyframe_points:
                if k.co.x>NECK_CUT:
                    for v in (k.co,k.handle_left,k.handle_right): v.x+=NECK_MORE
    for m in sc.timeline_markers:
        if m.frame>NECK_CUT: m.frame+=NECK_MORE
time_stretch()
T={k:(v+NECK_MORE if v>NECK_CUT else v) for k,v in T.items()}; END+=NECK_MORE; sc.frame_end=END

# the neck: smabo-mcu's random motion (random_motion.py, its defaults in config.py's neck group). Each move is
# 3-30° sideways and 2-6° up or down, both joints at once, each as fast as a head turns that far
# (peak 13.2 + 1.27 × degrees, deg/s) on the minimum-jerk curve, then a hold (1-5 s, 0.6 × after a glance).
# Pan on 本体, tilt on 首_チルト (- looks up), within the tilt's default range (-10..10).
def mj(t):   # servo_controller.smooth
    return t*t*t*(10+t*(-15+6*t))
def move(P,axis,f0,a,b):
    n=max(2,round(FPS*1.875*abs(b-a)/(13.2+1.27*abs(b-a))))
    for k in range(n+1): kf(P,'rotation_euler',f0+k,math.radians(a+(b-a)*mj(k/n)),axis,'LINEAR')
    return f0+n
t=T['neck']+24
kf(BODY,'rotation_euler',t,0,2); kf(r.NT,'rotation_euler',t,0,1)
for f0,(p0,p1),(q0,q1) in ((t,(0,22),(0,-4)),(t+53,(22,-8),(-4,2)),(t+98,(-8,0),(2,0))):   # a glance, another, back
    move(BODY,2,f0,p0,p1); move(r.NT,1,f0,q0,q1)

# ── captions: text strips in the video editor of the scene "動画", over the 3D frames (edit the words there) ──
mv,caption=movie(sc,OUT,END)
caption(TITLE,TAGLINE,8,T['phone']-4)
caption(L('あなたのスマホがロボットに','Your smartphone becomes a robot'),L('スマホが smabo の顔と頭になる',"Your phone is smabo's face and brain"),T['phone']+6,T['hand']-4)
caption(L('さまざまな形態に変形可能','Transforms into many forms'),'',T['hand']+20,T['nav']-4)   # stays up over the four forms; only the sub line changes
caption('',L('ハンド','Hand'),T['hand']+20,T['neck']-4)
caption('',L('首振り','Head rotation'),T['neck']+24,T['mobile']-4)
caption('',L('移動ロボット','Mobile robot'),T['mobile']+24,T['arm']-4)
caption('',L('ロボットアーム','Robot arm'),T['arm']+24,T['nav']-4)
caption(L('さらなる機能拡張も','Extend it further'),L('ナビゲーション','Navigation'),T['nav']+24,T['end']-4)   # in the full movie the PC clips (ros_nav, ros_plan) follow this
caption(TITLE,TAGLINE_2,T['end']+14,None,big=True)

finish(sc,mv,OUT,'smabo_intro')
if RENDER:
    fr_=os.environ.get('FRAMES')
    if fr_: sc.frame_start,sc.frame_end=map(int,fr_.split('-'))
    bpy.ops.render.render(animation=True,scene='3D')
