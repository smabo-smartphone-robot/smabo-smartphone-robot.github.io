"""What smabo is and does, on one screen at once. A 4 x 3 grid of small pictures, each playing one thing
(its 3D frames from the intro or a short clip) with its name, popping in one after another; the last cell holds the
title. It starts from the opening (clip_phone)'s last picture, which shrinks into the first cell.
It reuses the 3D frames already rendered (render them first: make_intro.sh, make_clip.sh).
  Blender -b --factory-startup -P make_teaser.py -- .work      -> .work/teaser/smabo_teaser.blend
  Blender -b .work/teaser/smabo_teaser.blend -S 動画 -a         -> .work/teaser/smabo_teaser.mp4
In Blender, each picture is an image strip in 動画 (its place and size under Transform) with its name as a text strip.
"""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from intro_common import FONT_B,FONT_R,FPS,L,SUF
W=os.path.abspath(sys.argv[sys.argv.index('--')+1]); OUT=W+'/teaser'; os.makedirs(OUT,exist_ok=True)
END=116; LEN=96; STEP=3; IN=12   # the movie's length, frames each picture plays, frames between pictures popping in, the zoom out
# (where the frames are, its first frame, the name shown, its last frame: it holds there), left to right, top to bottom
CUTS=[('clip_phone',20,L('あなたのスマホがロボットに','Your phone becomes a robot'),150),
      ('clip_size',24,L('10 cm³ の手のひらサイズ','Palm-sized: a 10 cm cube'),96),
      ('clip_build',24,L('工具なしで組み立て','Builds without tools'),162),
      ('clip_face',30,L('表情を変える','Changes its face'),150),
      ('clip_llm',110,L('LLM で制御','Controlled by an LLM'),206),
      ('intro',150,L('ハンド','Hand'),225),      # make_intro.py T: each form until the next starts
      ('intro',226,L('首振り','Head rotation'),301),
      ('intro',302,L('移動ロボット','Mobile robot'),387),
      ('intro',388,L('ロボットアーム','Robot arm'),473),
      ('clip_vision',20,L('スマホのセンサーの活用',"Uses your phone's sensors"),140),
      ('clip_ros_nav',100,L('ナビゲーション','Navigation'),292),
      ('clip_ros_plan',20,L('動作計画','Motion planning'),160)]
OWN3D=('clip_llm','clip_ros_nav','clip_ros_plan')   # words in their 3D: the English movie has its own frames
for s in list(bpy.data.scenes)[1:]: bpy.data.scenes.remove(s)
mv=bpy.data.scenes[0]; mv.name='動画'
for o in list(mv.objects): bpy.data.objects.remove(o)
mv.render.fps=FPS; mv.frame_start,mv.frame_end=1,END
se=mv.sequence_editor_create(); fb=bpy.data.fonts.load(FONT_B); fr=bpy.data.fonts.load(FONT_R)
bg=se.sequences.new_effect(name='背景',type='COLOR',channel=1,frame_start=1,frame_end=END+1); bg.color=(.86,.9,.95)
CW,CH,GAP=320,180,8; K=(CW-GAP)/1280   # a cell, the gap round each picture, a picture's scale
ch=2
for i,(src,f0,name,last) in enumerate(CUTS):
    c,r=i%4,i//4; cx,cy=CW*c+CW/2,CH*r+CH/2; pos=IN-2 if i==0 else IN//2+STEP*i   # the first comes in under the opening's last picture
    d=f'{W}/{src}/frames3d'+(SUF if src in OWN3D else '')+'/'
    st=se.sequences.new_image(f'{i+1:02d}_{name}',d+f'{f0:04d}.png',ch,pos); ch+=1
    for f in range(f0+1,f0+LEN): st.elements.append(f'{min(f,last):04d}.png')
    st.frame_final_end=END+1; st.blend_type='ALPHA_OVER'
    tf=st.transform; tf.offset_x,tf.offset_y=cx-640,360-cy
    for f,s in (((pos,K),) if i==0 else ((pos,.002),(pos+4,K*1.08),(pos+7,K))):   # pops in (from tiny: a scale of 0 shows the picture full size)
        tf.scale_x=tf.scale_y=s; tf.keyframe_insert('scale_x',frame=f); tf.keyframe_insert('scale_y',frame=f)
    t=se.sequences.new_effect(name='名前：'+name,type='TEXT',channel=ch,frame_start=pos+(2 if i==0 else 5),frame_end=END+1); ch+=1
    t.text=name; t.font=fb; t.font_size=20; t.blend_type='ALPHA_OVER'
    t.location=((cx-CW/2+GAP+6)/1280,1-(cy+CH/2-GAP-16)/720); t.align_x='LEFT'; t.align_y='CENTER'
    t.color=(1,1,1,1); t.use_box=True; t.box_color=(.05,.11,.2,.6); t.box_margin=.006
    mv.timeline_markers.new(name,frame=pos)
# the title in the last cell: 「smabo ってこんなロボット」
from intro_common import TITLE
for text,font,size,y,col in ((TITLE,fb,60,.155,(.08,.2,.38,1)),(L('ってこんなロボット','at a glance'),fr,26,.075,(.08,.2,.38,1))):
    t0=IN//2+STEP*len(CUTS); t=se.sequences.new_effect(name='題：'+text,type='TEXT',channel=ch,frame_start=t0,frame_end=END+1); ch+=1
    t.text=text; t.font=font; t.font_size=size; t.blend_type='ALPHA_OVER'; t.location=(.875,y); t.align_x='CENTER'; t.align_y='CENTER'; t.color=col
    t.blend_alpha=0; t.keyframe_insert('blend_alpha',frame=t0); t.blend_alpha=1; t.keyframe_insert('blend_alpha',frame=t0+7)
# from the opening: its last picture (clip_phone's, with the title) shrinks into the first cell
import subprocess
last=OUT+f'/オープニングの最後{SUF}.png'
subprocess.run(['ffmpeg','-v','error','-y','-sseof','-0.1','-i',f'{W}/clip_phone/clip_phone{SUF}.mp4','-frames:v','1','-update','1',last],check=True)
op=se.sequences.new_image('オープニングの最後',last,ch,1,fit_method='ORIGINAL'); op.frame_final_end=IN+2; op.blend_type='ALPHA_OVER'; ch+=1
tf=op.transform; tf.origin=(0,1)   # shrinks toward its top left corner, the first cell's
for f,s,a in ((1,1,1),(IN-2,K,1),(IN+1,K,0)):
    tf.scale_x=tf.scale_y=s; tf.offset_x=GAP/2*(1-s)/(1-K) if s<1 else 0; tf.offset_y=-GAP/2*(1-s)/(1-K) if s<1 else 0
    for k in ('scale_x','scale_y','offset_x','offset_y'): tf.keyframe_insert(k,frame=f)
    op.blend_alpha=a; op.keyframe_insert('blend_alpha',frame=f)
r=mv.render; r.resolution_x,r.resolution_y=1280,720; r.resolution_percentage=int(os.environ.get('RES','100'))
mv.view_settings.view_transform='Standard'; r.use_sequencer=True
r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='HIGH'
r.filepath=f'{OUT}/smabo_teaser{SUF}.mp4'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/smabo_teaser{SUF}.blend'); print('saved',OUT,mv.frame_end,'frames')
