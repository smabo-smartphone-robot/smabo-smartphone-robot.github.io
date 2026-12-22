"""Find things that run into each other in a movie's .blend (make_intro.py / make_clip.py): every few frames, the robot
(everything under 本体 that is shown) against each thing on the desk (laptop, notebook, pencil, mug, box, ...), and the
things on the desk against each other. Touching the desk top, the walls and flat marks on the desk (the planned path,
the goal's disc) does not count.
  Blender -b <file.blend> --python check_overlap.py -- [step]       prints OVERLAP <frame> <a> <b> lines, then a summary
"""
import bpy,sys
from mathutils.bvhtree import BVHTree
step=int((sys.argv[sys.argv.index('--')+1:] or ['6'])[0])
sc=bpy.data.scenes['3D']
SKIP=('机','壁_奥','壁_横','計画した経路','ゴールの印','コーヒー','ノートの紙')
def shown(o): return o.type in ('MESH','CURVE','FONT') and not o.hide_render
def tree(objs,dg):
    verts=[];polys=[]
    for o in objs:
        ev=o.evaluated_get(dg); me=ev.to_mesh(); mw=ev.matrix_world; n=len(verts)
        verts+= [mw@v.co for v in me.vertices]; polys+= [[n+i for i in p.vertices] for p in me.polygons]; ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts,polys) if polys else None
body=bpy.data.objects['本体']
def group_of(o):   # the top thing a part belongs to: the robot, or its own collection's object
    p=o
    while p.parent: p=p.parent
    return p
JOIN={'マグカップの取っ手':'マグカップ','ゴールの旗の棒':'ゴールの旗'}   # one thing made of several objects
found={}
for f in range(sc.frame_start,sc.frame_end+1,step):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    objs=[o for o in sc.objects if shown(o) and o.name not in SKIP and not o.name.startswith(('寸法','パチッ','吹き出し','表情_'))]
    groups={}
    for o in objs:
        g=group_of(o); k='ロボット' if g==body or g.name=='首の台' else JOIN.get(g.name,g.name)   # the neck's stand is part of smabo
        groups.setdefault(k,[]).append(o)
    trees={k:tree(v,dg) for k,v in groups.items()}
    ks=sorted(k for k in trees if trees[k])
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            if trees[a].overlap(trees[b]):
                print('OVERLAP',f,a,b); found.setdefault((a,b),[]).append(f)
for (a,b),fs in found.items(): print('SUMMARY',a,'x',b,'frames',fs[0],'-',fs[-1],f'({len(fs)} checks)')
print('CHECKED',sc.frame_start,sc.frame_end,'step',step,'pairs with overlap:',len(found))
