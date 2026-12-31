"""What smabo's movies share (make_intro.py, make_clip.py): helpers, the desk and its room, the light and camera,
the captions over the rendered 3D frames, and the render settings. Run inside Blender."""
import bpy,bmesh,math,os
from mathutils import Vector,Matrix
from types import SimpleNamespace

FPS=24
FONT_B='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'; FONT_R='/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc'
# the words on screen: Japanese, or English with SMABO_LANG=en (then the movies and .blend files end in _en)
EN=os.environ.get('SMABO_LANG','ja')=='en'; SUF='_en' if EN else ''
def L(ja,en):
    """the Japanese words, or the English ones in the English movies"""
    return en if EN else ja
TITLE='smabo'; TAGLINE=L('手のひらサイズのスマホロボット','A palm-sized smartphone robot')
TAGLINE_2=L('手のひらサイズの\nスマホロボット','A palm-sized\nsmartphone robot')   # the title's, in two lines
FORMS=['base','hand','neck','mobile','arm','nav']
LEG_SEAM=.0008   # the width of the line drawn where the neck stand's two halves meet, so they show as two legs (m)
NAMES=dict(base='ベース',hand='ハンド',neck='首振り',mobile='移動ロボット',arm='ロボットアーム',nav='ナビゲーション')

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=FPS; return sc
def coll(name,parent=None):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
def empty(name,loc=(0,0,0),c=None,parent=None,size=.03):
    e=bpy.data.objects.new(name,None); e.empty_display_size=size; e.location=loc; (c or bpy.context.scene.collection).objects.link(e)
    if parent: e.parent=parent
    return e
def kf(o,path,f,v,idx=None,interp='BEZIER'):
    if idx is None: setattr(o,path,v); o.keyframe_insert(path,frame=f)
    else: getattr(o,path)[idx]=v; o.keyframe_insert(path,index=idx,frame=f)
    ad=o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path==path and (idx is None or fc.array_index==idx):
                for k in fc.keyframe_points:
                    if k.co[0]==f: k.interpolation=interp
def parent_keep(o,p):
    bpy.context.view_layer.update(); mw=o.matrix_world.copy(); o.parent=p; o.matrix_parent_inverse=p.matrix_world.inverted(); o.matrix_world=mw
def bbox(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
def mid(o): lo,hi=bbox(o); return (lo+hi)/2
def key(o):
    lo,hi=bbox(o); return tuple(round(v*2000) for v in (*lo,*hi))   # half a millimetre
def mat(n,c,rough=.5,metal=0,emit=None,alpha=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    if alpha<1: b.inputs['Alpha'].default_value=alpha; m.blend_method='BLEND'; m.shadow_method='NONE'
    return m
def load(W,g):
    """One guide's robot (render_guides.py -> W/g_<guide>.glb): its meshes, in no collection yet."""
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{W}/g_{g}.glb'); objs=[o for o in set(bpy.data.objects)-before]
    for o in objs:
        for c in o.users_collection: c.objects.unlink(o)
    meshes=[o for o in objs if o.type=='MESH']
    for o in objs:
        if o.type!='MESH': bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return meshes
def set_origin(o):   # each part turns and grows about its own middle
    lo,hi=bbox(o); c=(lo+hi)/2; local=o.matrix_world.inverted()@c
    o.data.transform(Matrix.Translation(-local)); o.matrix_world=o.matrix_world@Matrix.Translation(local)
def show(o,f0,f1):   # visible from f0 to f1 (None: to the end)
    o.hide_render=o.hide_viewport=True
    if f0>1: kf(o,'hide_render',1,True,interp='CONSTANT'); kf(o,'hide_viewport',1,True,interp='CONSTANT')
    kf(o,'hide_render',f0,False,interp='CONSTANT'); kf(o,'hide_viewport',f0,False,interp='CONSTANT')
    if f1: kf(o,'hide_render',f1,True,interp='CONSTANT'); kf(o,'hide_viewport',f1,True,interp='CONSTANT')
def markers(sc,items):
    for n,f in items: sc.timeline_markers.new(n,frame=f)

def robot(W,forms=FORMS):
    """Load the guides' robots: smabo's body (core) and, per form, the parts it adds (extras), with the pivots that move.
    Returns a namespace with ROOT, BODY, core, extras, FC, FR, H (floor height), phone, PH, EYES, HANDS, NF, WHEELS, J1-J3, LH."""
    NF=J1=J2=J3=LH=None
    ROOT=coll('smabo'); BODY=empty('本体',c=ROOT,size=.08)
    raw={g:load(W,g) for g in forms}
    # the movie's Filmic look pales deep blues: the SG90s get a deeper blue here, so they look the same blue as in the guides' pictures
    if 'servo' in bpy.data.materials:
        m=bpy.data.materials['servo']; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.008,.045,.3,1)
    core=[o for o in raw['base'] if 'half_wall_plate' not in o.name]; corekeys={key(o) for o in core}
    for o in core: ROOT.objects.link(o)
    extras={}
    for g in forms:
        ex=[o for o in raw[g] if (g=='base' and 'half_wall_plate' in o.name) or (g!='base' and key(o) not in corekeys)]
        for o in raw[g]:
            if o not in ex and g!='base': bpy.data.objects.remove(o)
        extras[g]=ex
    FC={g:coll('形_'+NAMES[g],ROOT) for g in forms}; FR={}
    for g in forms:
        FR[g]=empty('形_'+NAMES[g]+'_の元',c=FC[g],parent=BODY,size=.02)
        for o in extras[g]: FC[g].objects.link(o)
    # floor height of each form (its lowest point sits on the desk)
    H={g:-min(bbox(o)[0].z for o in core+extras[g]) for g in forms}
    for o in core: parent_keep(o,BODY)
    for g in forms:
        for o in extras[g]: parent_keep(o,FR[g])
    bpy.context.view_layer.update()
    for o in core+[o for g in forms for o in extras[g]]: set_origin(o)

    # ── the moving parts: pivots and links, set up first, before any keyframe ──
    def pivot(name,loc,g,objs,c=None):
        P=empty(name,loc,c=c or FC[g],size=.02); parent_keep(P,FR[g])
        for o in objs: parent_keep(o,P)
        return P
    def by(g,part): return [o for o in extras[g] if part in o.name]
    # the phone (with its holders) and its eyes
    phone=[o for o in core if mid(o).x>.044 and not any(n in o.name for n in('base__1','cover_back','cover_smartphone'))]
    PH=empty('スマホ',c=ROOT,parent=BODY,size=.04)
    for o in phone: parent_keep(o,PH)
    EYES=[]
    for side,sgn in (('左',1),('右',-1)):
        es=[o for o in phone if o.name.startswith('Cylinder') and mid(o).y*sgn>0]
        if not es: continue
        big=max(es,key=lambda o:(bbox(o)[1]-bbox(o)[0]).length)
        E=empty('目_'+side,mid(big),c=ROOT,size=.01); parent_keep(E,PH)
        for o in es: parent_keep(o,E)
        EYES.append(E)
    # hands: each turns about its servo (sideways axis) in the middle of sg90_base
    HANDS=[]
    if 'hand' in forms:
      for side,part,x in (('左','arm_hand__1',.05-.0566),('右','arm_hand__2',.05-.0434)):
        os_=by('hand',part)
        if os_: HANDS.append((pivot('手_'+side,(x,mid(os_[0]).y,.05),'hand',os_),1 if side=='左' else -1))
    # neck (MG996R pan-tilt, neck_parts.py): the stand (pan_stand) stays while the rest pans with 本体;
    # the head tilts on 首_チルト about tilt_post's axle (along y, STEP x 54.33, z -2.48), the post and its horn lid
    # and pan_plate_top staying with the pan
    if 'neck' in forms: NF=empty('首の台',c=FC['neck'],size=.02); cn=NF.constraints.new('COPY_LOCATION'); cn.target=BODY
    if 'neck' in forms:
      for o in [o for o in extras['neck'] if 'pan_stand' in o.name]:
          # its two halves read as two legs: they stay where they meet, and a thin dark line is drawn where they meet
          # (in the movie only), around the front, the top and the back (the seam: STEP y 50, world y 0)
          if mid(o).y<0:   # pan_stand_left
              bm=bmesh.new(); bm.from_mesh(o.data); o.data.materials.append(mat('脚のつなぎ目',(.16,.16,.17),.6))
              M=o.matrix_world.inverted()@Matrix.Translation((0,0,-.0386))@Matrix.Diagonal((.1003,LEG_SEAM,.0404,1))
              new=bmesh.ops.create_cube(bm,size=1,matrix=M)['verts']
              for f in {f for v in new for f in v.link_faces}: f.material_index=len(o.data.materials)-1
              bm.to_mesh(o.data); bm.free()
          parent_keep(o,NF)
    # wheels: mobile (axle X 74, z -16.2 in the STEP) and nav (X 72.19, z -19)
    def wheels(g,ax,az):
        out=[]
        for side,sgn in (('左',1),('右',-1)):
            ws=[o for o in extras[g] if (':' not in o.name or o.name.startswith('adafruit')) and sgn*mid(o).y>.052 and math.hypot(mid(o).x-ax,mid(o).z-az)<.036]
            out.append(pivot('車輪_'+side+'_'+NAMES[g],(ax,sgn*.07,az),g,ws))
        return out
    WHEELS={g:wheels(g,*a) for g,a in (('mobile',(.05-.074,-.0162)),('nav',(.05-.07219,-.019))) if g in forms}
    # arm: joint 1 turns about the upright axis, joints 2 and 3 about the sideways axis (smabo-ros's heights)
    if 'arm' in forms: link3=by('arm','sg90_5'); link2=by('arm','sg90_4'); link1=by('arm','sg90_3')+by('arm','sg90_2__')
    def inside(o,group):
        c=mid(o)
        return any(all(bbox(p)[0][i]-.004<=c[i]<=bbox(p)[1][i]+.004 for i in range(3)) for p in group)
    if 'arm' in forms:
      for o in [o for o in extras['arm'] if ':' not in o.name and mid(o).z>.128 and abs(mid(o).y)<.035]:
        (link3 if inside(o,link3) else link2 if inside(o,link2) else link1).append(o)
    if 'arm' in forms: J3=pivot('アーム_関節3',(.0276,0,.1899),'arm',link3)
    if 'arm' in forms: J2=pivot('アーム_関節2',(.01,0,.1415),'arm',link2+[J3])
    if 'arm' in forms: J1=pivot('アーム_関節1',(.01,0,.105),'arm',link1+[J2])
    # nav: the LiDAR's head
    if 'nav' in forms: LH=pivot('LiDAR_頭',(0,0,.13),'nav',[o for o in extras['nav'] if bbox(o)[0].z>.1235 and abs(mid(o).x)<.02 and abs(mid(o).y)<.02])
    NT=None
    if 'neck' in forms:
        NT=empty('首_チルト',(.05-.05433,0,-.00248),c=FC['neck'],parent=BODY,size=.03)
        stay=('pan_stand','pan_plate_top','tilt_post','tilt_horn_lid')
        for o in [o for o in BODY.children if o not in (NT,FR['neck'])]: parent_keep(o,NT)   # the body and the other forms
        for o in [o for o in FR['neck'].children if not any(n in o.name for n in stay)]: parent_keep(o,NT)
    bpy.context.view_layer.update()
    return SimpleNamespace(**{k:v for k,v in locals().items() if not callable(v)})

def desk():
    """The wooden desk, two pale blue walls in the corner behind it, and a mug, a notebook and a pencil for size, at their
    real sizes beside smabo (10 cm): mug 8.4 cm across and 9.5 cm tall, notebook B5, pencil 17.6 cm x 8 mm.
    The laptop in make_clip.py is a 13-inch one: 30 x 21 cm, 1.2 cm thick."""
    D=coll('机と背景')
    def obj(name,mesh_op,m,**kw):
        mesh_op(**kw); o=bpy.context.object
        for cc in o.users_collection: cc.objects.unlink(o)
        D.objects.link(o); o.name=name; o.data.materials.append(m); return o
    WOOD=mat('木',(.55,.36,.2),.45)
    nt=WOOD.node_tree; bsdf=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,18,1)
    wave=nt.nodes.new('ShaderNodeTexNoise'); wave.inputs['Scale'].default_value=6; wave.inputs['Detail'].default_value=8; wave.inputs['Distortion'].default_value=2
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.42,.26,.14,1); ramp.color_ramp.elements[1].color=(.72,.52,.32,1)
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],wave.inputs['Vector']); nt.links.new(wave.outputs['Fac'],ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'],bsdf.inputs['Base Color'])
    obj('机',bpy.ops.mesh.primitive_cube_add,WOOD,size=1,location=(0,0,-.015)).scale=(1.4,1.4,.03)
    WALL=mat('壁',(.80,.88,.96),.9)
    nt=WALL.node_tree; geo=nt.nodes.new('ShaderNodeNewGeometry'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=.9
    rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.78,.86,.95,1); rp.color_ramp.elements[1].color=(.38,.55,.8,1)
    nt.links.new(geo.outputs['Position'],sep.inputs['Vector']); nt.links.new(sep.outputs['Z'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],rp.inputs['Fac']); nt.links.new(rp.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    for name,loc,rz in (('壁_奥',(-.7,0,.75),90),('壁_横',(0,-.7,.75),0)):   # two walls meet in the corner behind the desk
        w_=obj(name,bpy.ops.mesh.primitive_plane_add,WALL,size=1,location=loc); w_.scale=(4,1.5,1); w_.rotation_euler=(math.radians(90),0,math.radians(rz))
    MUG=mat('マグカップ',(.95,.55,.35),.3); MUGIN=mat('コーヒー',(.12,.06,.03),.2)
    obj('マグカップ',bpy.ops.mesh.primitive_cylinder_add,MUG,radius=.042,depth=.095,location=(-.2,.24,.0475),vertices=64)
    obj('コーヒー',bpy.ops.mesh.primitive_cylinder_add,MUGIN,radius=.038,depth=.002,location=(-.2,.24,.085),vertices=64)
    h=obj('マグカップの取っ手',bpy.ops.mesh.primitive_torus_add,MUG,major_radius=.024,minor_radius=.006,location=(-.2,.29,.05)); h.rotation_euler=(math.radians(90),0,0)
    NOTE=mat('ノート',(.25,.45,.7),.7); PAGE=mat('紙',(.96,.95,.92),.8)
    n1=obj('ノート',bpy.ops.mesh.primitive_cube_add,NOTE,size=1,location=(.12,.3,.004)); n1.scale=(.182,.257,.008); n1.rotation_euler=(0,0,math.radians(12))   # B5 (182 x 257 mm)
    n2=obj('ノートの紙',bpy.ops.mesh.primitive_cube_add,PAGE,size=1,location=(.12,.3,.0045)); n2.scale=(.178,.253,.0085); n2.rotation_euler=(0,0,math.radians(12))
    PEN=mat('鉛筆',(.98,.78,.15),.5)
    p=obj('鉛筆',bpy.ops.mesh.primitive_cylinder_add,PEN,radius=.004,depth=.176,location=(.2,.12,.004),vertices=6); p.rotation_euler=(0,math.radians(90),math.radians(-30))
    return D

def light_camera(sc,cam_loc=(.62,.5,.3),aim=(0,0,.07),lens=50,fstop=2.8):
    """The window light, a fill light, the room's colour, and a camera on a turntable (カメラの台) looking at カメラの的."""
    L_=coll('カメラ')
    sun=bpy.data.lights.new('窓の光','AREA'); sun.energy=60; sun.size=.8; sun.color=(1,.97,.92); so=bpy.data.objects.new('窓の光',sun); L_.objects.link(so)
    so.location=(.6,.5,.9); so.rotation_euler=(Vector((0,0,.05))-so.location).to_track_quat('-Z','Y').to_euler()
    fill=bpy.data.lights.new('補助の光','AREA'); fill.energy=18; fill.size=1; fo=bpy.data.objects.new('補助の光',fill); L_.objects.link(fo)
    fo.location=(-.3,.7,.5); fo.rotation_euler=(Vector((0,0,.05))-fo.location).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('部屋'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs['Color'].default_value=(.75,.82,.9,1); w.node_tree.nodes['Background'].inputs['Strength'].default_value=.6
    RIG=empty('カメラの台',c=L_,size=.05); AIM=empty('カメラの的',aim,c=L_,size=.02)
    cd=bpy.data.cameras.new('カメラ'); cam=bpy.data.objects.new('カメラ',cd); L_.objects.link(cam); sc.camera=cam; cam.parent=RIG
    cam.location=cam_loc; cd.lens=lens; cd.dof.use_dof=True; cd.dof.focus_object=AIM; cd.dof.aperture_fstop=fstop
    tr=cam.constraints.new('TRACK_TO'); tr.target=AIM; tr.track_axis='TRACK_NEGATIVE_Z'; tr.up_axis='UP_Y'
    return cam,RIG,AIM

def movie(sc,OUT,END,frames='frames3d'):
    """The scene 動画: the 3D scene's rendered frames (OUT/<frames>/####.png) with captions over them, as text strips
    in its video editor. Returns caption(text, sub, f0, f1, big=False)."""
    sc.name='3D'
    mv=bpy.data.scenes.new('動画'); mv.render.fps=FPS; mv.frame_start,mv.frame_end=1,END
    for m_ in sc.timeline_markers: mv.timeline_markers.new(m_.name,frame=m_.frame)
    se=mv.sequence_editor_create()
    os.makedirs(f'{OUT}/{frames}',exist_ok=True)
    st=se.sequences.new_image('3D の絵',f'{OUT}/{frames}/0001.png',1,1)
    for f in range(2,END+1): st.elements.append(f'{f:04d}.png')
    fb=bpy.data.fonts.load(FONT_B); fr=bpy.data.fonts.load(FONT_R); ch=[2]
    def caption(text,sub,f0,f1,big=False):
        """Bottom left, beside the robot: a white line on a dark band, a smaller one under it. big: the title, on the left."""
        f1=f1 or END+1
        if big:   # the title on the left, beside the robot; a line break in sub starts a new line
            lines=[(text,fb,110,.63)]+[(w,fr,40,.5-.07*i) for i,w in enumerate(sub.split('\n'))]
        else: lines=((text,fb,46,.15),(sub,fr,28,.075))
        for words,font,size,y in lines:
            if not words: continue
            s=se.sequences.new_effect(name='字幕：'+words,type='TEXT',channel=ch[0],frame_start=f0,frame_end=f1); ch[0]=ch[0]+1 if ch[0]<60 else 2   # a channel of its own, so the fades never mix
            s.text=words; s.font=font; s.font_size=size; s.blend_type='ALPHA_OVER'
            if big: s.location=(.05,y); s.align_x='LEFT'; s.align_y='CENTER'; s.color=(.08,.2,.38,1)
            else:
                s.location=(.05,y); s.align_x='LEFT'; s.align_y='CENTER'; s.color=(1,1,1,1)
                s.use_shadow=True; s.shadow_color=(0,.05,.12,.6); s.use_box=True; s.box_color=(.05,.11,.2,.55); s.box_margin=.012
            s.blend_alpha=0; s.keyframe_insert('blend_alpha',frame=f0); s.blend_alpha=1; s.keyframe_insert('blend_alpha',frame=f0+6)   # fade in and out
            if f1<=END: s.keyframe_insert('blend_alpha',frame=f1-6); s.blend_alpha=0; s.keyframe_insert('blend_alpha',frame=f1)
    return mv,caption

def finish(sc,mv,OUT,name,exposure=-.5,frames='frames3d'):
    """Render settings (3D -> OUT/<frames>/####.png; 動画 -> OUT/<name>.mp4) and save OUT/<name>.blend (<name>_en in English)."""
    name+=SUF
    for s_ in (sc,mv):
        r=s_.render; r.resolution_x,r.resolution_y=1280,720; r.resolution_percentage=int(os.environ.get('RES','100'))
    sc.render.engine='BLENDER_EEVEE'; sc.view_settings.view_transform='Filmic'; sc.view_settings.look='Medium High Contrast'; sc.view_settings.exposure=exposure
    sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{OUT}/{frames}/'
    e=sc.eevee; e.taa_render_samples=32; e.use_gtao=True; e.use_soft_shadows=True; e.shadow_cube_size='1024'; e.shadow_cascade_size='2048'; e.use_ssr=True
    mv.view_settings.view_transform='Standard'; mv.render.use_sequencer=True
    mr_=mv.render; mr_.image_settings.file_format='FFMPEG'; mr_.ffmpeg.format='MPEG4'; mr_.ffmpeg.codec='H264'; mr_.ffmpeg.constant_rate_factor='HIGH'
    mr_.filepath=f'{OUT}/{name}.mp4'
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend'); print('saved',f'{OUT}/{name}.blend',sc.frame_start,sc.frame_end)
