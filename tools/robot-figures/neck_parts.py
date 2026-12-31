"""The neck guide's pan-tilt parts (MG996R), into .work/guides/neck/ in place of the old neck's.

smabo-hardware has no assembly STEP of the pan-tilt neck yet, so its printed parts (stl/neck/mg996r/, in their print
orientation) are put where they sit in the assembled neck: each turned by quarter turns (R) and moved (t), in the
assembly STEP's mm frame (x back, phone at x 0; y left to right; z up, the head's bottom at z 0).
The places match the site's assembly movie (astro/public/assembly_movie/models/smabo_neck.glb).
The tilt axis: along y through x 54.33, z -2.48 (tilt_post's axle); the pan axis: upright through x 50, y 50.
Run with any Python 3: python3 neck_parts.py   (make_guides.sh runs it)
"""
import os,struct,glob
HERE=os.path.dirname(os.path.abspath(__file__))
H=os.environ.get('SMABO_HARDWARE',os.path.join(HERE,'..','..','..','smabo-hardware'))+'/stl/neck/mg996r/'
OUT=os.path.join(HERE,'.work','guides','neck')
PLACE={
    'tilt_post': ([[0, 0, -1], [-1, 0, 0], [0, 1, 0]], [86.33, 53.5, 12.76]),
    'tilt_holder_side': ([[0, -1, 0], [0, 0, -1], [1, 0, 0]], [50.0, 85.455, 50.0]),
    'tilt_holder_top': ([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [44.7, 24.66, 42.5]),
    'tilt_holder_bottom': ([[0, 1, 0], [0, 0, 1], [1, 0, 0]], [50.0, 14.65, 50.0]),
    'tilt_horn_lid': ([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [86.33, 66.7, 30.8]),
    'pan_plate_top': ([[-1, 0, 0], [0, 1, 0], [0, 0, -1]], [50.0, 50.0, -8.5]),
    'pan_stand_left': ([[-1, 0, 0], [0, 1, 0], [0, 0, -1]], [50.0, 75.0, -18.52]),
    'pan_stand_right': ([[-1, 0, 0], [0, 1, 0], [0, 0, -1]], [50.0, 26.5, -18.52]),
}
OLD=('pan_adapter','pan_plate_top','pan_stand_left','pan_stand_right')   # the old neck's parts in its assembly STEP
for f in glob.glob(os.path.join(OUT,'*.stl')):
    if os.path.basename(f).startswith(OLD): os.remove(f)
def mv(R,t,p): return [sum(R[i][k]*p[k] for k in range(3))+t[i] for i in range(3)]
for n,(R,t) in PLACE.items():
    b=open(H+n+'.stl','rb').read(); cnt=struct.unpack('<I',b[80:84])[0]; out=bytearray(b[:84])
    for i in range(cnt):
        r=struct.unpack('<12fH',b[84+50*i:134+50*i])
        nv=mv(R,[0,0,0],r[0:3]); vs=[mv(R,t,r[3+3*k:6+3*k]) for k in range(3)]
        out+=struct.pack('<12fH',*nv,*vs[0],*vs[1],*vs[2],r[12])
    open(os.path.join(OUT,n+'__1.stl'),'wb').write(out); print('placed',n,cnt,'triangles')
