"""The whole movie: the opening (make_teaser.py), then the intro (make_intro.py) cut into its parts, with the short
clips (make_clip.py) between them.
Each piece's 動画 scene (its rendered 3D frames and captions) comes in as a scene of its own, and the scene まとめ puts
them one after another as scene strips: in Blender, move or trim a strip to change the order, and open a piece's scene
to change its captions.
  Blender -b --factory-startup -P make_full.py -- .work      -> .work/full/smabo_full.blend
  Blender -b .work/full/smabo_full.blend -S まとめ -a          -> .work/full/smabo_full.mp4
Render the intro and the clips first (make_intro.sh, make_clip.sh): this only joins their frames.
"""
import bpy,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from intro_common import SUF   # _en: the English pieces, into smabo_full_en.mp4
W=os.path.abspath(sys.argv[sys.argv.index('--')+1]); OUT=W+'/full'; os.makedirs(OUT,exist_ok=True)
# (piece, first frame, last frame): None = the whole piece. The intro's parts by its timeline (make_intro.py T)
PIECES=[('phone',None,None),    # あなたのスマホがロボットに (the intro's own start, the phone going on, is left out)
        ('teaser',None,None),   # what smabo does, all on one screen (make_teaser.py)
        ('size',None,None),     # 10 cm³ の手のひらサイズ
        ('build',None,None),    # 工具なしで組み立て可能
        ('face',None,None),     # smabo の顔
        ('llm',None,None),      # LLM と連携
        ('intro',150,473),      # さまざまな形態に変形可能: hand, neck, mobile robot, robot arm
        ('vision',None,None),   # スマホのセンサーの活用: the phone's camera finds a ball and smabo follows it
        ('extend',None,None),   # さらなる機能拡張も: navigation and motion planning with the PC (make_extend.py)
        ('ending',None,None)]   # smabo / 手のひらサイズの / スマホロボット: the plainest smabo, turned a little toward us
for s in list(bpy.data.scenes)[1:]: bpy.data.scenes.remove(s)
src={}
for name in dict.fromkeys(p for p,_,_ in PIECES):
    path={'intro':f'{W}/intro/smabo_intro{SUF}.blend','teaser':f'{W}/teaser/smabo_teaser{SUF}.blend'}.get(name,f'{W}/clip_{name}/clip_{name}{SUF}.blend')
    with bpy.data.libraries.load(path) as (a,b): b.scenes=['動画']
    sc=b.scenes[0]; sc.name='動画_'+name; src[name]=sc
M=bpy.data.scenes[0]; M.name='まとめ'
for o in list(M.objects): bpy.data.objects.remove(o)
M.render.fps=24; M.render.resolution_x,M.render.resolution_y=1280,720; M.render.resolution_percentage=int(os.environ.get('RES','100'))
M.view_settings.view_transform='Standard'; M.render.use_sequencer=True
r=M.render; r.image_settings.file_format='FFMPEG'; r.ffmpeg.format='MPEG4'; r.ffmpeg.codec='H264'; r.ffmpeg.constant_rate_factor='HIGH'
r.filepath=f'{OUT}/smabo_full{SUF}.mp4'
se=M.sequence_editor_create(); pos=1
for i,(name,a,b) in enumerate(PIECES):
    sc=src[name]; a=a or sc.frame_start; b=b or sc.frame_end
    s=se.sequences.new_scene(f'{i+1:02d}_{name}',sc,1+i%2,pos-(a-sc.frame_start)); s.scene_input='SEQUENCER'
    s.frame_final_start=pos; s.frame_final_end=pos+(b-a+1)
    M.timeline_markers.new(s.name,frame=pos); pos+=b-a+1
M.frame_start,M.frame_end=1,pos-1
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/smabo_full{SUF}.blend'); print('saved',OUT,'frames',pos-1,f'({(pos-1)/24:.1f} s)')
