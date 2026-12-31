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
go('assembly/smabo_DG01D-E_ld19.step','main'); go('assembly/smabo_arm.step','arm')
# the plates over the holes: two half_wall_plate per hole. Its STEP is in the printing pose (outer face down on z=0, the
# pins up, the pins at x=18); here both halves go into one hole's frame: x, y 0..100, outside z 0..2, the pins z<0.
# The second half is the same part turned 180 degrees.
import Part
s=Part.read(H+'base/half_wall_plate.step')
M=FreeCAD.Matrix(0,1,0,50, 1,0,0,0, 0,0,-1,2, 0,0,0,1)
R=FreeCAD.Matrix(-1,0,0,100, 0,-1,0,100, 0,0,1,0, 0,0,0,1)
for k,m in ((1,M),(2,R.multiply(M))):
    h=s.transformGeometry(m)
    MeshPart.meshFromShape(Shape=h,LinearDeflection=.03,AngularDeflection=.12,Relative=False).write(OUT+'pad__half_wall_plate__%d.stl'%k)
