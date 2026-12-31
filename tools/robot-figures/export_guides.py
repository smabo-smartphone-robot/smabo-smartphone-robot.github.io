"""Each guide's finished smabo (an assembly STEP) -> fine STL, part by part, into .work/guides/<guide>/. Run with FreeCAD."""
import FreeCAD,Import,MeshPart,os,re
HERE=os.path.dirname(os.path.abspath(__file__))
H=os.environ.get('SMABO_HARDWARE',os.path.join(HERE,'..','..','..','smabo-hardware'))+'/step/assembly/'
GUIDES=dict(base='smabo_base',hand='smabo_hand',neck='smabo_neck',mobile='smabo_tt_motor',arm='smabo_arm',encmobile='smabo_DG01D-E',nav='smabo_DG01D-E_ld19')
ONLY=os.environ.get('GUIDES')
UNNAMED={(10,90,0,100,0,100):'base',(87,100,0,100,0,100):'cover_back_bread_board',(0,13,0,100,0,100):'cover_smartphone_base',
         (-17,3,50,128,35,65):'smartphone_long_width_75_height_11',(-17,3,-28,50,35,65):'smartphone_long_width_75_height_11',
         (-17,3,35,65,50,90):'smartphone_short_width_37_height_11',(-17,3,35,65,10,50):'smartphone_short_width_37_height_11'}
for g,f in GUIDES.items():
    if ONLY and g not in ONLY.split(','): continue
    out=os.path.join(HERE,'.work','guides',g,''); os.makedirs(out,exist_ok=True)
    d=FreeCAD.newDocument(g); Import.insert(H+f+'.step',g); n={}
    for o in d.Objects:
        if not hasattr(o,'Shape') or o.Shape.isNull() or o.TypeId!='Part::Feature': continue
        s=o.Shape.copy(); s.Placement=o.getGlobalPlacement(); b=s.BoundBox
        lab=re.sub(r'[^A-Za-z0-9_\-]','_',o.Label.split(' v')[0])
        if lab.startswith('Open_CASCADE'):   # smabo_base.step lost its part names: name them by where they sit
            lab=UNNAMED.get(tuple(round(v) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)),lab)
        n[lab]=n.get(lab,0)+1
        name=f'{lab}__{n[lab]}'
        print('P',g,name,[round(v,1) for v in(b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)])
        MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.15,Relative=False).write(out+name+'.stl')
    FreeCAD.closeDocument(d.Name)
    # the assembly STEPs still hold the old one-piece head box (base__1): it is drawn as the four base parts that snap
    # together (base.step: its outer face on z=0, the middle at y=0.17; turned about the box's long axis, x, at y=z=50)
    if os.path.exists(out+'base__1.stl'):
        import Part
        b=Part.read(H+'../base/base.step'); b.translate(FreeCAD.Vector(50,50-0.17,0))
        for k in range(4):
            q=b.copy(); q.rotate(FreeCAD.Vector(0,50,50),FreeCAD.Vector(1,0,0),90*k)
            MeshPart.meshFromShape(Shape=q,LinearDeflection=.05,AngularDeflection=.15,Relative=False).write(out+'base__%d.stl'%(k+1))
