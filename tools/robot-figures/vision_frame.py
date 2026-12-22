"""The 'vision' clip (make_clip.py): the green frame round the red ball in the phone camera's window, placed frame by
frame where the phone's camera sees the ball. make_clip.py runs it on the saved clip_vision.blend.
  Blender -b .work/clip_vision/clip_vision.blend --python vision_frame.py
"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
sc=bpy.data.scenes['3D']; mv=bpy.data.scenes['動画']; S2c=bpy.data.scenes['スマホのカメラ']; se=mv.sequence_editor
bx=se.sequences_all['検出の枠']; SEE=bx.frame_final_start; END=sc.frame_end; X,Y=1280-28-224,28+126
cam2=S2c.camera; bo=bpy.data.objects['赤いボール']
for f in range(SEE,END+1):
    sc.frame_set(f); m=cam2.matrix_world; rt,up=m.col[0].xyz.normalized(),m.col[1].xyz.normalized(); c=bo.matrix_world.translation
    pts=[world_to_camera_view(sc,cam2,c+d*bo.dimensions.x/2) for d in (rt,-rt,up,-up)]; ce=world_to_camera_view(sc,cam2,c)
    u0,u1=min(p.x for p in pts),max(p.x for p in pts); v0,v1=min(p.y for p in pts),max(p.y for p in pts)
    seen=ce.z>0 and 0<=ce.x<=1 and 0<=ce.y<=1
    side=max((u1-u0)*448,(v1-v0)*252)*1.3; px,py=X-224+ce.x*448, Y+126-ce.y*252   # in the movie's pixels (y down)
    bx.transform.offset_x,bx.transform.offset_y=px-640,360-py; bx.transform.scale_x=bx.transform.scale_y=side/200
    for k in ('offset_x','offset_y','scale_x','scale_y'): bx.transform.keyframe_insert(k,frame=f)
    for s_ in (bx,): s_.blend_alpha=1 if seen else 0; s_.keyframe_insert('blend_alpha',frame=f)
for s_ in (bx,):
    for fc in mv.animation_data.action.fcurves:
        if s_.name in fc.data_path and fc.data_path.endswith('blend_alpha'):
            for k in fc.keyframe_points: k.interpolation='CONSTANT'
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
