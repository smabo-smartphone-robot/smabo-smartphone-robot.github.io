"""「さらなる機能拡張も」 as one clip: navigation with the PC (clip ros_nav), then motion planning with the PC (clip ros_plan). The main line stays up all through; the sub
line changes from ナビゲーション to 動作計画. It reuses the 3D frames already rendered (make_clip.sh).
  Blender -b --factory-startup -P make_extend.py -- .work      -> .work/clip_extend/clip_extend.blend
  Blender -b .work/clip_extend/clip_extend.blend -S 動画 -a     -> .work/clip_extend/clip_extend.mp4
In Blender, each part is an image strip in 動画; the captions are text strips over them.
"""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from intro_common import FONT_B,FONT_R,FPS,L,SUF
W=os.path.abspath(sys.argv[sys.argv.index('--')+1]); OUT=W+'/clip_extend'; os.makedirs(OUT,exist_ok=True)
def frames(d): return sorted(int(f[:4]) for f in os.listdir(d) if f.endswith('.png'))
# (where the frames are, first frame, last frame, the sub line)
F3D='frames3d'+SUF   # both have words in their 3D (the laptop's screen)
PARTS=[('clip_ros_nav',1,frames(f'{W}/clip_ros_nav/{F3D}')[-1],L('ナビゲーション','Navigation')),
       ('clip_ros_plan',1,frames(f'{W}/clip_ros_plan/{F3D}')[-1],L('動作計画','Motion planning'))]
for s in list(bpy.data.scenes)[1:]: bpy.data.scenes.remove(s)
mv=bpy.data.scenes[0]; mv.name='動画'
for o in list(mv.objects): bpy.data.objects.remove(o)
se=mv.sequence_editor_create(); fb=bpy.data.fonts.load(FONT_B); fr=bpy.data.fonts.load(FONT_R)
pos=1; spans=[]
for i,(src,f0,f1,sub) in enumerate(PARTS):
    d=f'{W}/{src}/{F3D}/'
    st=se.sequences.new_image(f'{i+1}_{src}',d+f'{f0:04d}.png',1+i%2,pos)
    for f in range(f0+1,f1+1): st.elements.append(f'{f:04d}.png')
    mv.timeline_markers.new(src,frame=pos); spans.append((pos,pos+f1-f0+1,sub)); pos+=f1-f0+1
END=pos-1; mv.render.fps=FPS; mv.frame_start,mv.frame_end=1,END
ch=[3]
def caption(text,font,size,y,f0,f1):
    s=se.sequences.new_effect(name='字幕：'+text,type='TEXT',channel=ch[0],frame_start=f0,frame_end=f1); ch[0]+=1
    s.text=text; s.font=font; s.font_size=size; s.blend_type='ALPHA_OVER'; s.location=(.05,y); s.align_x='LEFT'; s.align_y='CENTER'
    s.color=(1,1,1,1); s.use_shadow=True; s.shadow_color=(0,.05,.12,.6); s.use_box=True; s.box_color=(.05,.11,.2,.55); s.box_margin=.012
    s.blend_alpha=0; s.keyframe_insert('blend_alpha',frame=f0); s.blend_alpha=1; s.keyframe_insert('blend_alpha',frame=f0+6)
    if f1<=END: s.keyframe_insert('blend_alpha',frame=f1-6); s.blend_alpha=0; s.keyframe_insert('blend_alpha',frame=f1)
caption(L('さらなる機能拡張も','Extend it further'),fb,46,.15,6,END+1)
caption(PARTS[0][3],fr,28,.075,6,spans[1][0]-2)
caption(PARTS[1][3],fr,28,.075,spans[1][0]+4,END+1)
r=mv.render; r.resolution_x,r.resolution_y=1280,720; r.resolution_percentage=int(os.environ.get('RES','100'))
mv.view_settings.view_transform='Standard'; r.use_sequencer=True
r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='HIGH'
r.filepath=f'{OUT}/clip_extend{SUF}.mp4'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/clip_extend{SUF}.blend'); print('saved',OUT,END,'frames')
