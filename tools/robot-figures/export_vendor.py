"""Makers' models of bought parts (fetch_vendor.sh -> .work/vendor/*.step) -> one STL per solid, with its kind,
into .work/vendor/<model>/ and parts.json (name, kind, bounds in mm). Run with FreeCAD."""
import FreeCAD,Import,MeshPart,os,re,json
V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'.work','vendor')
for f in sorted(os.listdir(V)):
    if not f.endswith('.step'): continue
    m=f[:-5]; out=os.path.join(V,m); os.makedirs(out,exist_ok=True); doc=FreeCAD.newDocument(); Import.insert(os.path.join(V,f),doc.Name); rows=[]
    for i,o in enumerate(o for o in doc.Objects if o.TypeId=='Part::Feature' and o.Shape.Solids):
        kind=re.sub(r'[\s_]*v?\d+$','',o.Label) or o.Label
        n=f'{i:03d}'; mesh=MeshPart.meshFromShape(Shape=o.Shape,LinearDeflection=.05,AngularDeflection=.3); mesh.write(os.path.join(out,n+'.stl'))
        b=o.Shape.BoundBox; rows.append(dict(name=n,label=o.Label,kind=kind,bounds=[round(v,2) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)]))
    json.dump(rows,open(os.path.join(out,'parts.json'),'w'),ensure_ascii=False,indent=0); print('M',m,len(rows))
