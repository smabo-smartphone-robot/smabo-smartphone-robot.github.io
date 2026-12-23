"""Short movies of single things smabo does, to try before they go into the introduction movie (make_intro.py).

  phone   あなたのスマホがロボットに: your phone, showing its home screen, comes in from your side and snaps onto the
          body; its screen turns into smabo's face, and smabo comes alive
  ending  the full movie's end: the plainest smabo, turned a little toward the camera, with the title
  vision  スマホのセンサーの活用: the phone's front camera finds a red ball (colour detection); smabo's eyes follow it
          and it drives up to it; a small window shows what the phone's camera sees
  face    表情を変える: the phone's screen shows the app's faces (intro_faces/*.png) one after another
  build   工具なしで組み立て: the parts fit together without tools, then the hand guide's parts fit on
  llm     LLM と話す: you ask it to move, it answers in a speech bubble and drives a little
  ros_nav   ナビゲーション: a laptop beside it shows smabo-ros's map (intro_screens/) while smabo drives
  size      大きさ: the plainest box (the padding plates on the top and sides, and the phone) with 10 cm lines
  ros_plan  動作計画: the laptop shows smabo-ros's 3D view of the arm while smabo moves its arm

Each is saved as .work/clip_<name>/clip_<name>.blend with the same layout as the introduction movie: the scene 3D
(the robot, the desk, the camera; motion as ordinary keyframes, markers at each step) and the scene 動画 (the 3D
frames with the captions as text strips). The faces are image planes named 表情_<name> on the phone; the speech
bubbles are 吹き出し_<name> (3D text: retype it in Blender's edit mode).
Run:
  Blender -b --factory-startup -P make_clip.py -- .work face         build and save the .blend
  make_clip.sh face build llm                                       build, render the 3D frames, then the movie
"""
import bpy,math,os,sys
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from intro_common import *
args=sys.argv[sys.argv.index('--')+1:]; W=os.path.abspath(args[0]); CLIP=args[1]
OUT=f'{W}/clip_{CLIP}'; os.makedirs(OUT,exist_ok=True)
# the clips with words inside the 3D (the speech bubble, the laptop's screen) render their own frames in English;
# the others share the Japanese 3D frames and only change the captions
F3D='frames3d'+(SUF if CLIP in ('llm','ros_nav','ros_plan') else '')
sc=new_scene()
FORMS_OF=dict(ending=['base'],vision=['base','mobile'],phone=['base'],face=['base'],build=['base'],llm=['base','mobile'],ros_nav=['base','nav'],ros_plan=['base','arm'],size=['base'])
r=robot(W,FORMS_OF[CLIP])
BODY=r.BODY

# ── the face on the phone: one image plane per expression, over the screen ──
def faces(names):
    scr=next(o for o in r.phone if o.name=='ph.001')   # the phone's screen
    lo,hi=bbox(scr)
    for E in r.EYES:   # the model's own eyes give way to the app's pictures
        for o in E.children: o.hide_render=o.hide_viewport=True
    C=coll('表情',r.ROOT); out={}
    for n in names:
        m=bpy.data.materials.new('表情_'+n); m.use_nodes=True; nt=m.node_tree
        for x in [x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']: nt.nodes.remove(x)
        tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(f'{HERE}/intro_faces/{n}.png')
        em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.35
        nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs['Emission'],nt.nodes['Material Output'].inputs['Surface'])
        bpy.ops.mesh.primitive_plane_add(size=1); p=bpy.context.object
        for c in p.users_collection: c.objects.unlink(p)
        C.objects.link(p); p.name='表情_'+n; p.data.materials.append(m)
        p.location=(hi.x+.0012,(lo.y+hi.y)/2,(lo.z+hi.z)/2); p.rotation_euler=(math.radians(90),0,math.radians(90)); p.scale=(hi.y-lo.y,hi.z-lo.z,1)
        parent_keep(p,r.PH); out[n]=p
    return out
def face_track(F,steps,end):
    """steps: (frame, name); a quick blink (closed) before each change. Each plane is shown in its own ranges."""
    ranges={n:[] for n in F}
    for i,(f,n) in enumerate(steps):
        f1=steps[i+1][0] if i+1<len(steps) else None
        ranges[n].append((f,(f1-3) if f1 else None))
        if f1: ranges['closed'].append((f1-3,f1))
    for n,p in F.items():
        rs=ranges[n]; vis=any(f0==1 for f0,_ in rs); p.hide_render=p.hide_viewport=not vis
        kf(p,'hide_render',1,not vis,interp='CONSTANT'); kf(p,'hide_viewport',1,not vis,interp='CONSTANT')
        for f0,f1 in rs:
            if f0>1: kf(p,'hide_render',f0,False,interp='CONSTANT'); kf(p,'hide_viewport',f0,False,interp='CONSTANT')
            if f1: kf(p,'hide_render',f1,True,interp='CONSTANT'); kf(p,'hide_viewport',f1,True,interp='CONSTANT')

# ── speech bubbles: white board, 3D text, always facing the camera ──
def bubble(name,text,loc,size=.02):
    C=bpy.data.collections.get('吹き出し') or coll('吹き出し')
    E=empty('吹き出し_'+name,loc,c=C,size=.01)
    fnt=bpy.data.fonts.load(FONT_B); cu=bpy.data.curves.new('吹き出し_'+name+'_文字','FONT'); cu.body=text; cu.font=fnt; cu.size=size
    cu.align_x='CENTER'; cu.align_y='CENTER'; t=bpy.data.objects.new('吹き出し_'+name+'_文字',cu); C.objects.link(t); t.parent=E; t.location=(0,0,.002)
    t.data.materials.append(mat('吹き出しの文字',(0,0,0),.9))
    bpy.context.view_layer.update(); w,h=t.dimensions.x+size*1.6,t.dimensions.y+size*1.2
    bpy.ops.mesh.primitive_plane_add(size=1); b=bpy.context.object
    for c in b.users_collection: c.objects.unlink(b)
    C.objects.link(b); b.name='吹き出し_'+name+'_台'; b.parent=E; b.data.transform(Matrix.Diagonal((w,h,1,1)))
    bv=b.modifiers.new('角を丸く','BEVEL'); bv.affect='VERTICES'; bv.width=min(w,h)*.4; bv.segments=8
    wh=mat('吹き出し',(1,1,1),.5,emit=(.9,.92,.95)); b.data.materials.append(wh)
    me=bpy.data.meshes.new('吹き出し_'+name+'_しっぽ'); me.from_pydata([(-.007,-h/2+.0005,0),(.007,-h/2+.0005,0),(-.011,-h/2-.016,0)],[],[(0,1,2)])
    tl=bpy.data.objects.new(me.name,me); C.objects.link(tl); tl.parent=E; me.materials.append(wh)
    tr=E.constraints.new('TRACK_TO'); tr.target=bpy.context.scene.camera; tr.track_axis='TRACK_Z'; tr.up_axis='UP_Y'
    return E
def pop(E,f0,f1):   # grows in at f0, shrinks away at f1
    for f,s in ((1,0),(f0,0),(f0+5,1.12),(f0+8,1)): kf(E,'scale',f,Vector((s,s,s)),interp='BEZIER')
    if f1:
        for f,s in ((f1-5,1),(f1,0)): kf(E,'scale',f,Vector((s,s,s)))

R=.0325
def drive(g,path):   # path: (frame, x, y, yaw deg) of the body. Two-wheel drive: it goes straight or turns on the spot,
    # never sideways; the wheels turn with the distance, and opposite ways when it turns (the left one back to turn left)
    bpy.context.view_layer.update(); inv=BODY.matrix_world.inverted()
    side={w:(inv@w.matrix_world.translation).y for w in r.WHEELS[g]}   # + on smabo's left
    for f,x,y,yaw in path:
        kf(BODY,'location',f,x,0); kf(BODY,'location',f,y,1); kf(BODY,'rotation_euler',f,math.radians(yaw),2)
    # each frame, from how the body really moves: the distance along its heading and the turn
    fc=BODY.animation_data.action.fcurves; X,Y,Z=fc.find('location',index=0),fc.find('location',index=1),fc.find('rotation_euler',index=2)
    dist=turn=0; prev=None
    for f in range(path[0][0],path[-1][0]+1):
        p=(X.evaluate(f),Y.evaluate(f),Z.evaluate(f))
        if prev:
            dist+=(p[0]-prev[0])*math.cos(p[2])+(p[1]-prev[1])*math.sin(p[2]); turn+=p[2]-prev[2]
        for w in r.WHEELS[g]: kf(w,'rotation_euler',f,(dist-side[w]*turn)/R,1,'LINEAR')
        prev=p

desk()
caps=[]   # (text, sub, f0, f1) for the captions, set below

if CLIP=='face':
    END=150; sc.frame_start,sc.frame_end=1,END
    names=['Normal','Smile','Angry','Sad','Wink']
    F=faces(names+['closed'])
    kf(BODY,'location',1,r.H['base'],2)
    steps=[(1,'Normal')]+[(30+24*i,n) for i,n in enumerate(names[1:])]+[(30+24*4,'Normal')]   # about a second each
    face_track(F,steps,END)
    markers(sc,[(n,f) for f,n in steps])
    # a little body language with each face
    def rot(axis,keys):
        for f,d in keys: kf(BODY,'rotation_euler',f,math.radians(d),axis)
    def hop(f,h=.012):
        for ff,z in ((f,0),(f+5,h),(f+10,0),(f+13,h*.3),(f+16,0)): kf(BODY,'location',ff,r.H['base']+z,2)
    t={n:f for f,n in steps[1:-1]}
    hop(t['Smile'])
    rot(2,[(t['Angry'],0),(t['Angry']+3,-8),(t['Angry']+6,8),(t['Angry']+9,-6),(t['Angry']+12,0)])
    rot(1,[(t['Sad'],0),(t['Sad']+6,7),(t['Sad']+18,7),(t['Sad']+23,0)])
    rot(0,[(t['Wink'],0),(t['Wink']+5,-8),(t['Wink']+18,-8),(t['Wink']+23,0)])
    cam,RIG,AIM=light_camera(sc,cam_loc=(.37,.15,.135),aim=(.04,-.03,.04),fstop=4)   # the phone big, just above and right of the caption
    lo_,hi_=bbox(next(o for o in r.phone if o.name=='ph.001'))
    FOC=empty('ピント',(hi_.x,(lo_.y+hi_.y)/2,(lo_.z+hi_.z)/2),c=AIM.users_collection[0],size=.01); cam.data.dof.focus_object=FOC   # sharp on the screen
    kf(RIG,'rotation_euler',1,math.radians(-8),2); kf(RIG,'rotation_euler',END,math.radians(8),2)
    caps=[(L('smabo の顔',"smabo's face"),'',6,None)]+[('',n,f+2,f+22) for f,n in steps[1:-1]]   # the sub line: the expression's name, as in the app

elif CLIP=='build':
    END=162; sc.frame_start,sc.frame_end=1,END
    kf(BODY,'location',1,r.H['base'],2)
    def named(*keys): return [o for o in r.core if any(k in o.name for k in keys)]
    pads=sorted(r.extras['base'],key=lambda o:(-mid(o).z,-mid(o).y))   # the plain plates that fill the holes: top, then the sides
    def centre(objs):
        pts=[mid(o) for o in objs if o.type=='MESH'] or [o.matrix_world.translation for o in objs]
        return sum(pts,Vector())/len(pts)
    def axis_of(objs):   # as the guide's assembly movie: straight in along the axis the part sits out on, from the body's middle
        c=centre(objs)-Vector((0,0,.05)); i=max(range(3),key=lambda k:abs(c[k])); d=Vector((0,0,0)); d[i]=1 if c[i]>=0 else -1; return d
    def snap_text(at,f):   # 「パチッ」 pops up where the part goes in, facing the camera
        C=bpy.data.collections.get('パチッ') or coll('パチッ')
        E=empty('パチッ_'+str(f),at,c=C,size=.01); cu=bpy.data.curves.new('パチッ_文字','FONT'); cu.body=L('パチッ','Snap!'); cu.font=bpy.data.fonts.load(FONT_B)
        cu.size=.024; cu.align_x='CENTER'; cu.align_y='CENTER'; o=bpy.data.objects.new('パチッ_文字_'+str(f),cu); C.objects.link(o); o.parent=E; o.location=(0,0,.002)
        o.data.materials.append(SNAP)
        bpy.context.view_layer.update(); w,h=o.dimensions.x+.016,o.dimensions.y+.01   # a dark tag behind it
        bpy.ops.mesh.primitive_plane_add(size=1); g=bpy.context.object
        for c in g.users_collection: c.objects.unlink(g)
        C.objects.link(g); g.name='パチッ_台_'+str(f); g.parent=E; g.data.transform(Matrix.Diagonal((w,h,1,1)))
        bv=g.modifiers.new('角を丸く','BEVEL'); bv.affect='VERTICES'; bv.width=h*.45; bv.segments=8; g.data.materials.append(SNAPBG)
        tr=E.constraints.new('TRACK_TO'); tr.target=sc.camera; tr.track_axis='TRACK_Z'; tr.up_axis='UP_Y'
        for ff,s in ((1,0),(f,0),(f+3*k,1.25),(f+6*k,1),(f+14*k,1),(f+18*k,0)): kf(E,'scale',round(ff),Vector((s,s,s)))
    CAM_LOC=(.37,.32,.24); cam,RIG,AIM=light_camera(sc,cam_loc=CAM_LOC,aim=(0,0,.055))
    kf(RIG,'rotation_euler',1,math.radians(-20),2); kf(RIG,'rotation_euler',END,math.radians(25),2)
    SNAP=mat('パチッ',(1,.55,.1),.4,emit=(1,.5,.08)); SNAPBG=mat('パチッの台',(.04,.07,.14),.6)
    # the guide's order (cover_smartphone_base, the long holders, the short ones, cover_back_bread_board); the phone slides
    # down between the holders once the lower one is on (the guide: 「スマホはスライドしてつけ外し」)
    # the phone goes on whole: its four holders are already round it, and the lot snaps onto the front cover
    steps=[('前のカバー',named('cover_smartphone'),None),('背面のカバー',named('cover_back'),None),('スマホ（押さえ 4 つ付き）',[r.PH],Vector((1,0,0))),
           ('穴埋めの板（上）',[pads[0]],None),('穴埋めの板（横）',[pads[1]],None),('穴埋めの板（横）',[pads[2]],None)]
    f=24; marks=[]; FAR,NEAR=.09,.006
    for i,(label,objs,how) in enumerate(steps):
        k=1 if i==0 else .6   # the first one at an easy pace, the rest snap on one after another
        def at_(*kv): return [(ff if ff<=f else round(f+(ff-f)*k),v) for ff,v in kv]
        marks.append((label,f)); slide=how=='slide'
        d=Vector((0,0,1)) if slide else (how or axis_of(objs))
        own=False
        # slide straight in, slow down, stop just short; then snap home with a tiny overshoot
        keys=at_((1,d*FAR),(f,d*FAR),(f+12,d*NEAR),(f+16,d*NEAR),(f+18,d*-.0008),(f+21,Vector((0,0,0)))) if not slide else \
             at_((1,d*FAR),(f,d*FAR),(f+20,Vector((0,0,0))))
        for o in objs:
            if own:
                d=axis_of([o]); keys=at_((1,d*FAR),(f,d*FAR),(f+12,d*NEAR),(f+16,d*NEAR),(f+18,d*-.0008),(f+21,Vector((0,0,0))))
            if o.type=='MESH': show(o,f,None)
            for c in o.children_recursive:   # the eyes come with the phone
                if c.type=='MESH': show(c,f,None)
            for ff,v in keys:
                o.delta_location=v; o.keyframe_insert('delta_location',frame=ff)
                if ff==keys[2][0] and not slide:
                    for fc in (o.animation_data.action.fcurves if o.animation_data else []):
                        if fc.data_path=='delta_location':
                            for k_ in fc.keyframe_points:
                                if k_.co[0]==keys[3][0]: k_.interpolation='LINEAR'
            o.delta_location=(0,0,0)
        if not slide:
            for ff,z in at_((f+17,0),(f+18,-.0012),(f+20,.0004),(f+23,0)): kf(BODY,'delta_location',ff,z,2)   # the body gives a little
            snap_text(centre(objs)*Vector((1,1,0))+d*.02*Vector((1,1,0))+Vector((0,0,.13)),round(f+18*k))
        f+=30 if i==0 else 15
    markers(sc,marks)
    for P,sgn in r.HANDS:   # done: one short wave
        t_=f+4
        for ff,dd in ((t_,0),(t_+8,-50*sgn),(t_+16,10*sgn),(t_+24,0)): kf(P,'rotation_euler',ff,math.radians(dd),1)
    # the 「パチッ」 tags go on a layer of their own (scene パチッの層, frames_snap/), laid over the movie: always on top of
    # the parts, and sharp (its camera, the same shot, has no depth of field)
    SL=bpy.data.collections['パチッ']; sc.collection.children.unlink(SL)
    cam_s=cam.copy(); cam_s.data=cam.data.copy(); cam_s.data.dof.use_dof=False; cam_s.name=cam_s.data.name='パチッのカメラ'; SL.objects.link(cam_s)
    St=bpy.data.scenes.new('パチッの層'); St.collection.children.link(SL); St.collection.children.link(bpy.data.collections['カメラ'])
    St.camera=cam_s; St.world=sc.world; St.frame_start,St.frame_end=1,END
    caps=[(L('工具なしで組み立て可能','Builds without tools'),L('パーツは、パチッとはめ込むだけ','The parts just snap into place'),8,None)]

elif CLIP=='phone':
    OPEN_SHIFT=float(os.environ.get('OPEN_SHIFT','.035')); OPEN_BACK=float(os.environ.get('OPEN_BACK','1.2'))
    END=150; sc.frame_start,sc.frame_end=1,END
    kf(BODY,'location',1,r.H['base'],2)
    F=faces(['Normal','closed','Smile'])
    hm=F['Normal'].copy(); hm.data=F['Normal'].data.copy();   # its own mesh: the material sits on the mesh
    F['Normal'].users_collection[0].objects.link(hm); hm.name='表情_home'   # the phone's home screen
    m=F['Normal'].active_material.copy(); m.name='表情_home'; next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE').image=bpy.data.images.load(f'{HERE}/intro_faces/home.png')
    hm.active_material=m; F['home']=hm
    S=50   # the phone snaps home
    face_track(F,[(1,'home'),(S+14,'Normal'),(S+44,'Smile')],END)
    # your phone comes in from your side (toward the camera, a little to the right), tilted as if held, and snaps on
    d0=Vector((.2,.11,.05)); NEAR=Vector((.006,0,0))
    for ff,v,rz,ry in ((1,d0,28,-10),(8,d0,28,-10),(S-14,NEAR,0,0),(S-4,NEAR,0,0),(S-2,Vector((-.0008,0,0)),0,0),(S+1,Vector((0,0,0)),0,0)):
        r.PH.delta_location=v; r.PH.keyframe_insert('delta_location',frame=ff)
        r.PH.delta_rotation_euler=(0,math.radians(ry),math.radians(rz)); r.PH.keyframe_insert('delta_rotation_euler',frame=ff)
    r.PH.delta_location=(0,0,0); r.PH.delta_rotation_euler=(0,0,0)
    for ff,z in ((S-3,0),(S-2,-.0012),(S,.0004),(S+3,0)): kf(BODY,'delta_location',ff,z,2)   # the body gives a little
    # comes alive: looks up, then a hop and a wave with the smile
    for ff,dd in ((S+14,0),(S+20,-6),(S+30,4),(S+38,0)): kf(BODY,'rotation_euler',ff,math.radians(dd),1)
    h=S+44
    for ff,z in ((h,0),(h+5,.014),(h+10,0),(h+13,.004),(h+16,0)): kf(BODY,'location',ff,r.H['base']+z,2)
    for P,sgn in r.HANDS:
        for ff,dd in ((h,0),(h+10,-50*sgn),(h+20,10*sgn),(h+30,-50*sgn),(h+40,10*sgn),(h+52,0)): kf(P,'rotation_euler',ff,math.radians(dd),1)
    markers(sc,[('スマホが来る',8),('はまる',S),('顔になる',S+14),('笑う',h)])
    cam,RIG,AIM=light_camera(sc,cam_loc=(.39,.185,.15),aim=(.03,-.015,.028),fstop=4)   # the phone big; at the end it clears the caption
    # focus on the phone's screen where it ends up: sharp once it is on, soft while it is still near you
    lo_,hi_=bbox(next(o for o in r.phone if o.name=='ph.001'))
    FOC=empty('ピント',(hi_.x,(lo_.y+hi_.y)/2,(lo_.z+hi_.z)/2),c=AIM.users_collection[0],size=.01); cam.data.dof.focus_object=FOC
    kf(RIG,'rotation_euler',1,math.radians(-6),2); kf(RIG,'rotation_euler',END,math.radians(10),2)
    # once the face is on, the camera eases back and aside so smabo sits right of the title (as at the end)
    A0=AIM.location.copy(); C0=cam.location.copy(); SIDE=Vector((.49,-.87,0))*OPEN_SHIFT
    for ff,a_,c_ in ((S+2,A0,C0),(S+22,A0+SIDE,A0+SIDE+(C0-A0)*OPEN_BACK)):
        kf(AIM,'location',ff,a_); kf(cam,'location',ff,c_)
    caps=[]   # no caption: the title, as at the end

elif CLIP=='vision':
    END=140; sc.frame_start,sc.frame_end=1,END
    for o in r.extras['base']: o.hide_render=o.hide_viewport=True
    H=r.H['mobile']; kf(BODY,'location',1,H,2)
    # the phone's front camera: the phone lies sideways as the face, so the camera is at one short end of the screen,
    # half way up (about 10 cm above the desk), looking straight ahead. 23 mm equivalent (iPhone 16 and earlier):
    # about 79 deg across and 47 deg up and down, so it sees nothing on the desk nearer than about 15 cm
    sc.frame_set(1); bpy.context.view_layer.update()
    lo_,hi_=bbox(next(o for o in r.phone if o.name=='ph.001'))
    cd2=bpy.data.cameras.new('スマホのカメラ'); cam2=bpy.data.objects.new('スマホのカメラ',cd2); cd2.lens=23; cd2.sensor_width=36; cd2.sensor_fit='HORIZONTAL'; cd2.clip_start=.005
    CC=coll('スマホのカメラ'); CC.objects.link(cam2)
    CAMP=Vector((hi_.x+.0005,hi_.y-.008,(lo_.z+hi_.z)/2)); print('VISION phone camera at',tuple(round(v,4) for v in CAMP))
    cam2.location=CAMP; cam2.rotation_euler=(math.radians(90),0,math.radians(-90))
    parent_keep(cam2,r.PH)
    bpy.ops.mesh.primitive_cylinder_add(radius=.0022,depth=.0008,location=CAMP,rotation=(0,math.radians(90),0)); lens_=bpy.context.object; lens_.name='カメラの穴'
    for c in lens_.users_collection: c.objects.unlink(lens_)
    CC.objects.link(lens_); lens_.data.materials.append(mat('カメラの穴',(.01,.01,.012),.2)); parent_keep(lens_,r.PH)
    # the eyes: the iris, pupil and shine slide inside the white, toward where smabo looks
    look=[]
    for E in r.EYES:
        kids=sorted(E.children,key=lambda o:-(bbox(o)[1]-bbox(o)[0]).length)[1:]
        for c in kids:
            M=(E.matrix_world@c.matrix_parent_inverse).inverted().to_3x3()@BODY.matrix_world.to_3x3(); look.append((c,M))
    def gaze(f,dy,dz=0):   # dy: to smabo's left (+) or right (-), up to 7 mm
        for c,M in look: c.delta_location=M@Vector((0,dy,dz)); c.keyframe_insert('delta_location',frame=f)
    # the red ball (7 cm) and where smabo stops: the phone's camera 25 cm from the ball (31 cm from smabo's middle),
    # so the ball stays whole in its picture
    BR=.035
    bpy.ops.mesh.primitive_uv_sphere_add(radius=BR,segments=48,ring_count=24); bo=bpy.context.object
    for c in bo.users_collection: c.objects.unlink(bo)
    VC=coll('ボール'); VC.objects.link(bo); bo.name='赤いボール'
    for pl in bo.data.polygons: pl.use_smooth=True
    bo.data.materials.append(mat('赤いボール',(.85,.06,.05),.35))
    def ang(v): return math.degrees(math.atan2(v.y,v.x))
    def unit(a): return Vector((math.cos(math.radians(a)),math.sin(math.radians(a))))
    STOP=.31
    CY,CX=CAMP.y,CAMP.x   # the camera sits CY to smabo's left and CX ahead of its middle
    def approach(P,B):   # smabo turns so the phone's camera (not its middle) points at the ball, then drives straight up to it
        v=B-P; L=v.length; a=ang(v)-math.degrees(math.asin(CY/L)); along=L*math.cos(math.radians(ang(v)-a))
        return a,P+unit(a)*(along-CX-(STOP-.064))
    P0=Vector((-.35,-.33)); B1=P0+unit(12)*.56; a1,S1=approach(P0,B1)
    B2=S1+unit(a1+40)*.5; a2,S2=approach(S1,B2); IN=B1+unit(-58)*.4
    print('VISION B1',tuple(B1),'S1',tuple(S1),'B2',tuple(B2),'S2',tuple(S2))
    # one run: the ball rolls in, smabo sees it and turns to it, and sets off; the ball rolls on, and smabo follows it
    # round in one smooth curve (two wheels: it always drives the way it faces), stopping in front of it
    T=dict(see=20,turn=26,go=38,roll=56,rolled=100,stop=112)
    for f,v in ((1,IN),(4,IN),(30,B1),(T['roll'],B1),(T['rolled'],B2)): kf(bo,'location',f,Vector((v.x,v.y,BR)))
    gaze(1,0); gaze(T['see'],.0045,-.002); gaze(T['turn'],.0045,-.002); gaze(T['go'],0,-.002)   # looks at it, then turns to it
    gaze(T['roll']+6,.005,-.002); gaze(T['rolled'],.002,-.002); gaze(T['stop'],0,-.002); gaze(END,0,-.001)   # follows it as it rolls off
    L_=(S2-P0).length; c1=P0+unit(a1)*L_*.45; c2=S2-unit(a2)*L_*.45   # a curve from P0 (facing the ball) to S2 (facing it again)
    def bez(u): return (1-u)**3*P0+3*(1-u)**2*u*c1+3*(1-u)*u**2*c2+u**3*S2
    path=[(1,P0.x,P0.y,a1-25),(T['turn'],P0.x,P0.y,a1-25)]; yaw=a1
    for f in range(T['go'],T['stop']+1,2):
        s=(f-T['go'])/(T['stop']-T['go']); u=s*s*(3-2*s)   # eases off at both ends
        p=bez(u); q=bez(min(u+.01,1)) if u<1 else p+unit(a2)*.01; a=ang(q-p) if u<1 else a2
        a+=360*round((yaw-a)/360); yaw=a; path.append((f,p.x,p.y,a))
    drive('mobile',path)
    markers(sc,[('ボールが来る',4),('見つける',T['see']),('向く',T['turn']),('近づく',T['go']),('ボールが転がる',T['roll']),('止まる',T['stop'])])
    for n,xy in (('ノート',(0,.34)),('ノートの紙',(0,.34)),('鉛筆',(.42,.3))): bpy.data.objects[n].location.xy=xy   # out of the ball's and smabo's way
    cam,RIG,AIM=light_camera(sc,cam_loc=(.9,.05,.5),aim=(-.02,-.1,0),fstop=6)   # in front of smabo, which drives toward the camera; the window is at the top right
    kf(RIG,'rotation_euler',1,math.radians(-4),2); kf(RIG,'rotation_euler',END,math.radians(6),2)
    # what the phone's camera sees: its own scene with the same things, and a green frame round the ball (only there)
    S2c=bpy.data.scenes.new('スマホのカメラ')
    for c in sc.collection.children: S2c.collection.children.link(c)
    for o in sc.collection.objects: S2c.collection.objects.link(o)
    S2c.camera=cam2; S2c.world=sc.world; S2c.frame_start,S2c.frame_end=1,END
    SEE=T['see']   # from here the frame round the ball shows in the phone camera's window (drawn in the movie)
    caps=[(L('スマホのセンサーの活用',"Uses your phone's sensors"),L('マイク・カメラ・GPS・IMU','Microphone, camera, GPS, IMU'),8,None)]

elif CLIP=='ending':   # the full movie's end: the plainest smabo (just the phone on its body), turned a little toward us, with the title
    END=96; sc.frame_start,sc.frame_end=1,END
    kf(BODY,'location',1,r.H['base'],2)
    F=faces(['Normal','closed','Wink']); face_track(F,[(1,'Normal'),(40,'Normal'),(70,'Wink')],END)   # one blink, then a wink to end on
    for f,d in ((70,0),(75,-8)): kf(BODY,'rotation_euler',f,math.radians(d),0)   # with a little tilt of the head, held
    YAW=float(os.environ.get('YAW','25')); kf(BODY,'rotation_euler',1,math.radians(YAW),2)   # after the face is put on the phone
    cam,RIG,AIM=light_camera(sc)   # as at the intro's end: drawing back slowly, smabo on the right of the title
    kf(RIG,'rotation_euler',1,math.radians(15),2); kf(RIG,'rotation_euler',END,math.radians(18),2)
    for f,z,x,s in ((1,.065,.02,1.0),(END,.07,0,1.22)):   # nearer than the intro's end: this smabo is shorter
        kf(AIM,'location',f,z,2); kf(AIM,'location',f,x,0); cam.location=Vector((.62,.5,.3))*s; kf(cam,'location',f,cam.location.copy())
    caps=[]; ending_title=True

elif CLIP=='llm':
    T=dict(ask=24,think=70,answer=90,drive=110,stop=182)
    END=T['stop']+24; sc.frame_start,sc.frame_end=1,END
    for o in r.extras['base']: o.hide_render=o.hide_viewport=True
    F=faces(['Normal','closed','Smile'])
    H=r.H['mobile']; kf(BODY,'location',1,H,2); kf(BODY,'location',1,-.04,0)
    markers(sc,[('話しかける',T['ask']),('考える',T['think']),('答える',T['answer']),('動く',T['drive']),('止まる',T['stop'])])
    face_track(F,[(1,'Normal'),(T['answer'],'Smile')],END)
    cam,RIG,AIM=light_camera(sc,cam_loc=(.5,.42,.25),aim=(.05,0,.09),fstop=5.6)
    kf(RIG,'rotation_euler',1,math.radians(4),2); kf(RIG,'rotation_euler',END,math.radians(-6),2)
    ca=AIM.constraints.new('COPY_LOCATION'); ca.target=BODY; ca.use_z=False; ca.use_offset=True; ca.influence=.7
    B1=bubble('考え中','…',(0,0,.19)); B2=bubble('返事',L('はーい、少し前に進みます','Sure, moving forward a little'),(0,0,.19))
    for B in (B1,B2): parent_keep(B,BODY)
    pop(B1,T['think'],T['answer']-2); pop(B2,T['answer'],END+4)
    drive('mobile',[(T['drive'],-.04,0,0),(T['stop'],.1,0,0)])
    caps=[(L('LLM と連携','Works with LLMs'),L('LLM と連携して smabo を制御','Control smabo through an LLM'),6,None)]
    you=(L('「smabo、少し前に進んで」','「smabo, move forward a little」'),T['ask'],T['answer']-4)

elif CLIP in ('ros_nav','ros_plan'):
    import subprocess
    nav=CLIP=='ros_nav'; g='nav' if nav else 'arm'
    END=292 if nav else 160; sc.frame_start,sc.frame_end=1,END   # nav: drives, turns to the camera and smiles; plan: moves once
    for o in r.extras['base']: o.hide_render=o.hide_viewport=True
    kf(BODY,'location',1,r.H[g],2)
    # the laptop's screen: smabo-ros's page with its moving part (the left half of the GIF) laid in, 24 frames a second
    S=f'{HERE}/intro_screens'; SCR=OUT+'/screen'+SUF; os.makedirs(SCR,exist_ok=True); lang=L('ja','en')
    if nav: page,gif,crop,box=f'{S}/screen_nav_{lang}.png',f'{S}/nav.gif','crop=396:320:0:0,scale=-1:600','436:128'
    else:   page,gif,crop,box=f'{S}/screen_plan_{lang}.png',f'{S}/plan.gif','crop=384:340:0:0,scale=-1:610','492:112'
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',page,'-stream_loop','-1','-i',gif,'-filter_complex',
        f'[1:v]fps=24,{crop}[m];[0:v][m]overlay={box}:shortest=1,format=rgb24','-frames:v',str(END),SCR+'/%04d.png'],check=True)
    # a laptop on the desk behind smabo, turned toward the camera; ノートパソコン (where it is), its lid opens about the hinge
    LC=coll('ノートパソコン'); LP=empty('ノートパソコン',(-.2,-.13,0),c=LC,size=.05); LP.rotation_euler=(0,0,math.radians(32))
    ALU=mat('アルミ',(.62,.64,.68),.35,.6); KEYS=mat('キーボード',(.08,.08,.09),.6); BEZ=mat('画面の縁',(.03,.03,.035),.3)
    def box_(name,m,size,loc,parent):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
        for c in o.users_collection: c.objects.unlink(o)
        LC.objects.link(o); o.name=name; o.data.materials.append(m); o.data.transform(Matrix.Diagonal((*size,1))); o.location=loc; o.parent=parent
        bv=o.modifiers.new('角','BEVEL'); bv.width=min(size)*.3; bv.segments=3; return o
    box_('ノートパソコン_本体',ALU,(.21,.30,.012),(0,0,.006),LP)
    box_('ノートパソコン_キーボード',KEYS,(.09,.26,.001),(-.035,0,.0125),LP)
    box_('ノートパソコン_タッチパッド',mat('タッチパッド',(.5,.52,.56),.3,.5),(.06,.1,.0006),(.065,0,.0122),LP)
    HG=empty('ノートパソコン_ちょうつがい',(-.105,0,.012),c=LC,parent=LP,size=.02); HG.rotation_euler=(0,math.radians(-105),0)
    box_('ノートパソコン_ふた',ALU,(.2,.30,.006),(.1,0,-.003),HG)
    box_('ノートパソコン_画面の縁',BEZ,(.19,.29,.0006),(.1,0,-.0063),HG)   # the screen side is the lid's underside (it faces down when shut)
    m=bpy.data.materials.new('PC の画面'); m.use_nodes=True; nt=m.node_tree
    for x in [x for x in nt.nodes if x.type=='BSDF_PRINCIPLED']: nt.nodes.remove(x)
    tex=nt.nodes.new('ShaderNodeTexImage'); im=bpy.data.images.load(SCR+'/0001.png'); im.source='SEQUENCE'; tex.image=im
    iu=tex.image_user; iu.frame_duration=END; iu.frame_start=1; iu.frame_offset=0; iu.use_auto_refresh=True
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=1.1
    nt.links.new(tex.outputs['Color'],em.inputs['Color']); nt.links.new(em.outputs['Emission'],nt.nodes['Material Output'].inputs['Surface'])
    bpy.ops.mesh.primitive_plane_add(size=1); sp=bpy.context.object
    for c in sp.users_collection: c.objects.unlink(sp)
    LC.objects.link(sp); sp.name='ノートパソコン_画面'; sp.data.materials.append(m)
    sp.data.transform(Matrix.Diagonal((.283,.168,1,1)))
    for d_ in sp.data.uv_layers.active.data: d_.uv.x,d_.uv.y=1-d_.uv.x,1-d_.uv.y   # seen from the lid's underside: turn the picture over and up
    sp.parent=HG; sp.location=(.102,0,-.0068); sp.rotation_euler=(math.radians(180),0,math.radians(-90))
    # 1280x760: the picture's top is at the lid's far edge (+x of the lid), its left at +y
    cam,RIG,AIM=light_camera(sc,cam_loc=(.86,.48,.44) if not nav else (1.05,.6,.75),aim=(-.05,-.03,.09) if not nav else (0,.05,-.01),fstop=8)
    kf(RIG,'rotation_euler',1,math.radians(-6),2); kf(RIG,'rotation_euler',END,math.radians(6),2)
    F=faces(['Normal','closed','Smile'])
    face_track(F,[(1,'Normal'),(268,'Smile')] if nav else [(1,'Normal'),(130,'Smile')],END)   # nav: smiles once it has turned to the camera
    if nav:
        kf(r.LH,'rotation_euler',1,0,2,'LINEAR'); kf(r.LH,'rotation_euler',END,math.radians(360*END/FPS*1.5),2,'LINEAR')
        # a goal on the desk and a box in the way; the planned path (cyan, as Nav2 draws it) appears, then smabo follows it
        NC=coll('ナビゲーション')
        # laid out across the picture: the start on the left, the goal on the right, the box between them; the path bulges
        # toward the camera round the box. R_ is the picture's right on the desk, D_ toward the camera
        C_=Vector((0,.12)); R_=Vector((-.5,.866)); D_=Vector((.866,.5))
        def at(u,v): return C_+R_*u+D_*v
        START=tuple(at(-.24,0)); GOAL=tuple(at(.24,0))
        for n,xy in (('マグカップ',(-.3,.48)),('コーヒー',(-.3,.48)),('マグカップの取っ手',(-.3,.53))): bpy.data.objects[n].location.xy=xy   # clear of the goal
        for n in ('ノート','ノートの紙','鉛筆'): bpy.data.objects[n].hide_render=bpy.data.objects[n].hide_viewport=True   # out of the way: only the box is in the path
        def thing(name,op,m,**kw):
            op(**kw); o=bpy.context.object
            for c in o.users_collection: c.objects.unlink(o)
            NC.objects.link(o); o.name=name; o.data.materials.append(m); return o
        # the obstacle: a 500 ml plastic bottle (6.5 cm across, 20.5 cm tall), tall enough to cross the LiDAR's scan at 16-18 cm
        PET=mat('ペットボトル',(.78,.9,.97),.15); CAP=mat('キャップ',(.92,.94,.96),.5); LBL=mat('ラベル',(.15,.55,.85),.5)
        bx=thing('ペットボトル',bpy.ops.mesh.primitive_cylinder_add,PET,radius=.0325,depth=.17,location=(*C_,.085),vertices=48)
        for n,m,kw in (('ペットボトルの肩',PET,dict(radius1=.0325,radius2=.013,depth=.024,location=(*C_,.182))),
                       ('ペットボトルのキャップ',CAP,dict(radius1=.0148,radius2=.0148,depth=.012,location=(*C_,.199))),
                       ('ペットボトルのラベル',LBL,dict(radius1=.0333,radius2=.0333,depth=.06,location=(*C_,.1)))):
            o=thing(n,bpy.ops.mesh.primitive_cone_add,m,vertices=48,**kw); o.parent=bx; o.matrix_parent_inverse=bx.matrix_world.inverted()
        GM=mat('ゴール',(.1,.75,.35),.4,emit=(.05,.6,.25))
        g_=thing('ゴールの印',bpy.ops.mesh.primitive_cylinder_add,GM,radius=.022,depth=.002,location=(*GOAL,.001),vertices=48)
        FL=tuple(at(.36,-.05))   # the flag stands just past the goal, clear of smabo as it turns there
        pole=thing('ゴールの旗の棒',bpy.ops.mesh.primitive_cylinder_add,mat('旗の棒',(.85,.85,.85),.4),radius=.0015,depth=.07,location=(*FL,.035))
        me=bpy.data.meshes.new('ゴールの旗'); me.from_pydata([(0,0,.07),(0,0,.05),(0,.022,.06)],[],[(0,1,2)])
        fl=bpy.data.objects.new('ゴールの旗',me); NC.objects.link(fl); fl.location=(*FL,0); me.materials.append(GM)
        for o in (g_,pole,fl):
            o.scale=(0,0,0); kf(o,'scale',1,Vector((0,0,0))); kf(o,'scale',14,Vector((0,0,0))); kf(o,'scale',20,Vector((1.15,1.15,1.15))); kf(o,'scale',24,Vector((1,1,1)))
        # the path: one even arc round the bottle (a circle through the start, the goal and a point 20 cm in front of the
        # bottle), so smabo turns at one steady, gentle rate (about 35 deg/s) instead of swinging round at the top.
        # smabo's corners reach 11 cm out and the bottle is 3.3 cm round: this keeps 5.8 cm between them
        HB,HC=.2,.24; RA=(HC*HC+HB*HB)/(2*HB); PH_=math.asin(HC/RA)
        pts=[at(RA*math.sin(s),HB-RA+RA*math.cos(s)) for s in (-PH_+2*PH_*i/48 for i in range(49))]
        cu=bpy.data.curves.new('計画した経路','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0016; sp_=cu.splines.new('POLY'); sp_.points.add(len(pts)-1)
        for i,p_ in enumerate(pts): sp_.points[i].co=(p_.x,p_.y,.002,1)
        cu.bevel_factor_mapping_end='SPLINE'; pa=bpy.data.objects.new('計画した経路',cu); NC.objects.link(pa); cu.materials.append(mat('経路',(0,.8,.9),.4,emit=(0,.75,.9)))
        cu.bevel_factor_end=0; cu.keyframe_insert('bevel_factor_end',frame=30); cu.bevel_factor_end=1; cu.keyframe_insert('bevel_factor_end',frame=52)   # drawn from start to goal
        # drive along it; yaw follows the path
        t0,t1=64,182; path=[]; dist=[0]   # about 15 cm/s (half again the earlier pace: twice looked sped up)
        for i in range(1,len(pts)): dist.append(dist[-1]+(pts[i]-pts[i-1]).length)
        for i,p_ in enumerate(pts):
            nx=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; yaw=math.degrees(math.atan2(nx.y,nx.x))
            if path: yaw+=360*round((path[-1][3]-yaw)/360)   # no jump at ±180 deg: that would spin it round in a frame
            path.append((round(t0+(t1-t0)*dist[i]/dist[-1]),p_.x,p_.y,yaw))
        path[-1]=(t1,path[-1][1],path[-1][2],path[-2][3])
        drive('nav',[(1,START[0],START[1],path[0][3])]+path)
        # at the goal, turn on the spot to look at the camera
        cam_=Vector((1.05,.6)); face=math.degrees(math.atan2(cam_.y-GOAL[1],cam_.x-GOAL[0])); y_end=path[-1][3]
        face+=360*round((y_end-face)/360)
        kf(BODY,'rotation_euler',t1+6,math.radians(y_end),2); kf(BODY,'rotation_euler',t1+84,math.radians(face),2)   # under Nav2's max_vel_theta (1.5 rad/s) all the way
        for i,w in enumerate(r.WHEELS['nav']):   # the wheels turn opposite ways to spin it
            a=w.animation_data.action.fcurves.find('rotation_euler',index=1).evaluate(t1)
            kf(w,'rotation_euler',t1+6,a,1); kf(w,'rotation_euler',t1+84,a+(1 if i%2 else -1)*math.radians(face-y_end)*.075/R,1)
        for ob in [BODY]+r.WHEELS['nav']:   # an even pace along the path, easing only at the start and the goal
            for fc in ob.animation_data.action.fcurves:
                if fc.data_path in ('location','rotation_euler') and not (ob is BODY and fc.data_path=='location' and fc.array_index==2):
                    for k in fc.keyframe_points: k.interpolation='LINEAR' if t0<k.co[0]<t1-12 else 'BEZIER'
        markers(sc,[('ゴールを決める',14),('経路を計画',30),('走り出す',t0),('ゴール',t1)])
        caps=[(L('さらなる機能拡張も','Extend it further'),L('ナビゲーション','Navigation'),8,None)]
    else:
        kf(BODY,'location',1,.1,0); kf(BODY,'location',1,.12,1); kf(BODY,'rotation_euler',1,math.radians(25),2)   # nearer the middle, clear of the mug
        def place(n,x,y,rz=None):   # the notebook and the pencil, moved back from smabo so they don't crowd it
            o=bpy.data.objects[n]; o.location.x,o.location.y=x,y
            if rz is not None: o.rotation_euler.z=math.radians(rz)
        place('ノート',.12,-.33,25); place('ノートの紙',.12,-.33,25); place('鉛筆',.25,-.17,-35)   # on the left of the picture, above the captions
        def rot(P,axis,keys):
            for f,d in keys: kf(P,'rotation_euler',f,math.radians(d),axis)
        for t0 in (20,):   # the same as plan.gif: from upright, bend forward to the goal, then back
            rot(r.J1,2,[(t0,0),(t0+40,25),(t0+100,25),(t0+130,0)])
            rot(r.J2,1,[(t0,0),(t0+40,35),(t0+100,35),(t0+130,0)])
            rot(r.J3,1,[(t0,0),(t0+40,55),(t0+100,55),(t0+130,0)])
        markers(sc,[('計画して動く',20)])
        caps=[(L('さらなる機能拡張も','Extend it further'),L('動作計画','Motion planning'),8,None)]

elif CLIP=='size':
    END=96; sc.frame_start,sc.frame_end=1,END
    kf(BODY,'location',1,r.H['base'],2)
    cam,RIG,AIM=light_camera(sc,cam_loc=(.44,.36,.25),aim=(0,.01,.035),fstop=5.6)   # aimed low, so the box sits up clear of the caption
    kf(RIG,'rotation_euler',1,math.radians(-22),2); kf(RIG,'rotation_euler',END,math.radians(16),2)
    # dimension lines: each grows out from its middle, its end marks pop on, then its label; 寸法_<向き>
    DC=coll('寸法'); LINE=mat('寸法の線',(.95,.32,.02),.35,emit=(.45,.12,0)); TAG=mat('寸法の札',(.005,.012,.03),.35); TXT=mat('寸法の文字',(1,1,1),.5,emit=(1,1,1))
    fnt=bpy.data.fonts.load(FONT_B)
    def rod(name,a,b,rad,parent=None):
        a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=rad,depth=(b-a).length,vertices=16); o=bpy.context.object
        for c in o.users_collection: c.objects.unlink(o)
        DC.objects.link(o); o.name=name; o.data.materials.append(LINE)
        o.location=(a+b)/2; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o
    def dim(name,a,b,tick,f,label='10 cm',off=Vector((0,0,0))):
        a,b,tick=Vector(a),Vector(b),Vector(tick)
        L=rod('寸法_'+name,a,b,.0016)
        for ff,s in ((1,0),(f,0),(f+14,1)): L.scale=(1,1,s); L.keyframe_insert('scale',frame=ff)
        show(L,f+1,None)   # hidden until it grows (at length 0 its round end still shows as a dot)
        for i,e in enumerate((a,b)):
            T_=rod(f'寸法_{name}_端{i+1}',e-tick,e+tick,.0013)
            for ff,s in ((1,0),(f+12,0),(f+16,1)): T_.scale=(s,s,s); T_.keyframe_insert('scale',frame=ff)
        E=empty('寸法_'+name+'_札',(a+b)/2+off,c=DC,size=.01)
        cu=bpy.data.curves.new('寸法_'+name+'_文字','FONT'); cu.body=label; cu.font=fnt; cu.size=.013; cu.align_x='CENTER'; cu.align_y='CENTER'
        tx=bpy.data.objects.new(cu.name,cu); DC.objects.link(tx); tx.parent=E; tx.location=(0,0,.002); tx.data.materials.append(TXT)
        bpy.context.view_layer.update(); w,h=tx.dimensions.x+.012,tx.dimensions.y+.008
        bpy.ops.mesh.primitive_plane_add(size=1); g=bpy.context.object
        for c in g.users_collection: c.objects.unlink(g)
        DC.objects.link(g); g.name='寸法_'+name+'_台'; g.parent=E; g.data.transform(Matrix.Diagonal((w,h,1,1)))
        bv=g.modifiers.new('角を丸く','BEVEL'); bv.affect='VERTICES'; bv.width=h*.45; bv.segments=8; g.data.materials.append(TAG)
        tr=E.constraints.new('TRACK_TO'); tr.target=cam; tr.track_axis='TRACK_Z'; tr.up_axis='UP_Y'
        for ff,s in ((1,0),(f+14,0),(f+19,1.15),(f+22,1)): kf(E,'scale',ff,Vector((s,s,s)))
    lo=Vector((-.05,-.052,0)); hi=Vector((.05,.052,.102))   # the box: covers front and back, plates on the sides and top
    dim('幅',(.09,lo.y,.001),(.09,hi.y,.001),(.006,0,0),24,off=Vector((.0,0,.012)))
    dim('奥行き',(lo.x,.075,.001),(hi.x,.075,.001),(0,.006,0),24,off=Vector((0,.022,.012)))   # out past the line, clear of the phone
    dim('高さ',(lo.x,.075,0),(lo.x,.075,hi.z),(0,.006,0),24,off=Vector((0,.032,0)))   # the label beside the line, not on it
    markers(sc,[('幅・奥行き・高さ',24)])   # all three at once
    caps=[(L('10 cm³ の手のひらサイズ','Palm-sized: a 10 cm cube'),'',8,None)]

mv,caption=movie(sc,OUT,END,F3D)
for c in caps: caption(*c)
if CLIP=='ending': caption(TITLE,TAGLINE_2,14,None,big=True)
if CLIP=='phone':   # the full movie's opening: up out of black, and the title once the phone has become smabo's face
    caption(TITLE,'',S+20,None,big=True); caption('',TAGLINE_2,S+30,None,big=True)   # the name, then what it is
    for s_ in mv.sequence_editor.sequences_all:   # each line rises a little as it fades in
        if s_.name.startswith('字幕：'):
            f0=s_.frame_final_start; y=s_.location[1]
            for f,dy in ((f0,-.025),(f0+10,0)): s_.location[1]=y+dy; s_.keyframe_insert('location',index=1,frame=f)
    bk=mv.sequence_editor.sequences.new_effect(name='黒から',type='COLOR',channel=70,frame_start=1,frame_end=19); bk.color=(0,0,0); bk.blend_type='ALPHA_OVER'
    for f,a in ((1,1),(6,1),(18,0)): bk.blend_alpha=a; bk.keyframe_insert('blend_alpha',frame=f)
if CLIP=='llm':   # what you say: your own speech bubble at the top left, its tail pointing out of the picture toward you
    import subprocess
    png=f'{OUT}/あなたの吹き出し{SUF}.png'; said=you[0].strip('「」')   # what is said alone, no 「あなた」 over it
    w=int(subprocess.run(['/opt/homebrew/bin/magick','-font',FONT_B,'-pointsize','38','label:'+said,'-format','%w','info:'],capture_output=True,text=True).stdout)
    x0,y0,x1,y1=64,40,64+w+56,150; tail='100,146 150,146 34,212'
    shape=['-draw',f'roundrectangle {x0},{y0} {x1},{y1} 34,34','-draw',f'polygon {tail}']
    subprocess.run(['/opt/homebrew/bin/magick','-size','1280x720','xc:none',
        '(','-size','1280x720','xc:none','-fill','rgba(0,0,0,0.35)',*shape,'-blur','0x6','-geometry','+3+5',')','-composite',
        '-fill','#e3efff',*shape,
        '-font',FONT_B,'-pointsize','38','-fill','#0d1626','-annotate',f'+{x0+28}+{y0+69}',said,png],check=True)
    se=mv.sequence_editor; s=se.sequences.new_image(name='あなたの吹き出し',filepath=png,channel=61,frame_start=you[1])
    s.frame_final_duration=you[2]-you[1]; s.blend_type='ALPHA_OVER'
    s.transform.origin=(34/1280,1-212/720)   # grows out of the tail's tip
    for f,k in ((you[1],0),(you[1]+5,1.1),(you[1]+8,1),(you[2]-5,1),(you[2],0)):
        s.transform.scale_x=s.transform.scale_y=k; s.transform.keyframe_insert('scale_x',frame=f); s.transform.keyframe_insert('scale_y',frame=f)
if CLIP=='build':   # the 「パチッ」 layer (rendered to frames_snap/) over the picture
    St=bpy.data.scenes['パチッの層']; St.render.engine='BLENDER_EEVEE'; St.render.resolution_x,St.render.resolution_y=1280,720
    St.render.resolution_percentage=int(os.environ.get('RES','100')); St.eevee.taa_render_samples=16; St.render.film_transparent=True
    St.view_settings.view_transform='Filmic'; St.view_settings.look='Medium High Contrast'; St.view_settings.exposure=-.5
    St.render.image_settings.file_format='PNG'; St.render.image_settings.color_mode='RGBA'; St.render.filepath=OUT+'/frames_snap'+SUF+'/'
    st=mv.sequence_editor.sequences.new_image('パチッ',OUT+'/frames_snap'+SUF+'/0001.png',63,1,fit_method='ORIGINAL')
    for f in range(2,END+1): st.elements.append(f'{f:04d}.png')
    st.blend_type='ALPHA_OVER'
if CLIP=='vision':   # top right: what the phone's camera sees (its scene renders to frames_cam/), with a white edge
    S2c=bpy.data.scenes['スマホのカメラ']; S2c.render.engine='BLENDER_EEVEE'; S2c.render.resolution_x,S2c.render.resolution_y=448,252
    S2c.render.resolution_percentage=int(os.environ.get('RES','100')); S2c.eevee.taa_render_samples=16
    S2c.view_settings.view_transform='Filmic'; S2c.view_settings.look='Medium High Contrast'; S2c.view_settings.exposure=-.5
    S2c.render.image_settings.file_format='PNG'; S2c.render.filepath=OUT+'/frames_cam/'
    se=mv.sequence_editor; X,Y=1280-28-224,28+126   # the window's middle
    ed=se.sequences.new_effect(name='カメラの枠',type='COLOR',channel=62,frame_start=1,frame_end=END+1); ed.color=(1,1,1); ed.blend_type='ALPHA_OVER'
    ed.transform.scale_x,ed.transform.scale_y=(448+10)/1280,(252+10)/720; ed.transform.offset_x,ed.transform.offset_y=X-640,360-Y
    st=se.sequences.new_image('スマホのカメラの映像',OUT+'/frames_cam/0001.png',63,1,fit_method='ORIGINAL')
    for f in range(2,END+1): st.elements.append(f'{f:04d}.png')
    st.blend_type='ALPHA_OVER'; st.transform.offset_x,st.transform.offset_y=X-640,360-Y
    # the frame round the ball where the phone's camera sees it (placed frame by frame after saving, below)
    import subprocess
    from bpy_extras.object_utils import world_to_camera_view
    png=OUT+'/検出の枠.png'
    subprocess.run(['/opt/homebrew/bin/magick','-size','200x200','xc:none','-fill','none','-stroke','#3dff8f','-strokewidth','10','-draw','rectangle 5,5 194,194',png],check=True)
    bx=se.sequences.new_image('検出の枠',png,65,SEE,fit_method='ORIGINAL'); bx.frame_final_end=END+1; bx.blend_type='ALPHA_OVER'
finish(sc,mv,OUT,'clip_'+CLIP,frames=F3D)
if CLIP=='ros_nav':   # the map on the laptop's screen, drawn from this scene (the saved file), frame by frame
    import subprocess
    subprocess.run([bpy.app.binary_path,'-b',f'{OUT}/clip_ros_nav{SUF}.blend','--python',f'{HERE}/nav_map.py'],check=True)
if CLIP=='vision':   # place the frame round the ball, frame by frame: in the saved file, where the motion is worked out right
    import subprocess
    subprocess.run([bpy.app.binary_path,'-b',f'{OUT}/clip_vision{SUF}.blend','--python',f'{HERE}/vision_frame.py'],check=True)
