"""STEP -> fine STL, part by part, into .work/step/. Run with FreeCAD (make.sh)."""
import FreeCAD,Import,Mesh,MeshPart,os,re
HERE=os.path.dirname(os.path.abspath(__file__))
H=os.environ.get('SMABO_HARDWARE',os.path.join(HERE,'..','..','..','smabo-hardware'))+'/step/'
OUT=os.path.join(HERE,'.work','step','')
os.makedirs(OUT,exist_ok=True)
def go(f,tag,only=None):
    d=FreeCAD.newDocument(tag); Import.insert(H+f,tag); n={}
    for o in d.Objects:
        if not hasattr(o,'Shape') or o.Shape.isNull() or o.TypeId!='Part::Feature': continue
        lab=re.sub(r'[^A-Za-z0-9_\-]','_',o.Label.split(' v')[0]); p=o
        s=o.Shape.copy(); s.Placement=o.getGlobalPlacement(); n[lab]=n.get(lab,0)+1
        path=[q.Label for q in o.InListRecursive]
        name=f'{tag}__{lab}__{n[lab]}'
        b=s.BoundBox
        print('P',name,[round(v,1) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)],path[:3])
        if only and not any(k in lab or any(k in q for q in path) for k in only): continue
        MeshPart.meshFromShape(Shape=s,LinearDeflection=.03,AngularDeflection=.12,Relative=False).write(OUT+name+'.stl')
go('assembly/smabo_DG01D-E_ld19.step','main'); go('assembly/smabo_arm.step','arm'); go('base/padding_plate.step','pad')
