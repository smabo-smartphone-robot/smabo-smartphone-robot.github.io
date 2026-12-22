"""Each guide's finished smabo (an assembly STEP) -> fine STL, part by part, into .work/guides/<guide>/. Run with FreeCAD."""
import FreeCAD,Import,MeshPart,os,re
HERE=os.path.dirname(os.path.abspath(__file__))
H=os.environ.get('SMABO_HARDWARE',os.path.join(HERE,'..','..','..','smabo-hardware'))+'/step/assembly/'
GUIDES=dict(base='smabo_base',hand='smabo_hand',neck='smabo_neck',mobile='smabo_tt_motor',arm='smabo_arm',encmobile='smabo_DG01D-E',nav='smabo_DG01D-E_ld19')
ONLY=os.environ.get('GUIDES')
for g,f in GUIDES.items():
    if ONLY and g not in ONLY.split(','): continue
    out=os.path.join(HERE,'.work','guides',g,''); os.makedirs(out,exist_ok=True)
    d=FreeCAD.newDocument(g); Import.insert(H+f+'.step',g); n={}
    for o in d.Objects:
        if not hasattr(o,'Shape') or o.Shape.isNull() or o.TypeId!='Part::Feature': continue
        lab=re.sub(r'[^A-Za-z0-9_\-]','_',o.Label.split(' v')[0]); n[lab]=n.get(lab,0)+1
        s=o.Shape.copy(); s.Placement=o.getGlobalPlacement(); b=s.BoundBox
        name=f'{lab}__{n[lab]}'
        print('P',g,name,[round(v,1) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
        MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.15,Relative=False).write(out+name+'.stl')
    FreeCAD.closeDocument(d.Name)
