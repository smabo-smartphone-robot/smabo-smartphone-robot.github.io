"""Put the renders and the words together into one page (.work/p2.html). Run in .work/."""
import base64, json, math
INK,SUB,LINE,OK,NG='#1f2937','#5b6472','#d9dee6','#0f8a5f','#b42318'
BLUE,ORG,GRN='#2563eb','#d9600a','#0f8a5f'
P=json.load(open('pts.json'))
VW,M,RH,TOP=900,26,322,122
IW,IH,IX,IY=350,280,8,28          # the picture in its row
def T(x,y,s,size=16,c=INK,w=400,a='start'): return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{c}" font-weight="{w}" text-anchor="{a}">{s}</text>'
def at(p): return IX+p[0]*IW, IY+p[1]*IH
def line(a,b,c,w=2.5,ends=''): return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c}" stroke-width="{w}" {ends}/>'
def mk(c): n=c[1:]; return f'<marker id="a{n}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
def both(c): return f'marker-start="url(#a{c[1:]})" marker-end="url(#a{c[1:]})"'
def one(c): return f'marker-end="url(#a{c[1:]})"'
def tag(x,y,s,c,a='middle'):
    w=len(s)*14.5+16; x0={'middle':x-w/2,'start':x,'end':x-w}[a]
    return f'<rect x="{x0:.0f}" y="{y-16:.0f}" width="{w:.0f}" height="23" rx="6" fill="#fff" stroke="{c}" stroke-width="1.5"/>'+T(x0+w/2,y+1,s,14,c,700,'middle')
def wheel():
    q=P['wheel']; l,r=at(q['l']),at(q['r']); y=max(l[1],r[1])+16
    a,b=(l[0],y),(r[0],y)
    return line(l,(l[0],y+7),BLUE,1.5)+line(r,(r[0],y+7),BLUE,1.5)+line(a,b,BLUE,2.5,both(BLUE))+tag((a[0]+b[0])/2,y+24,'車輪の間隔',BLUE)
def joint():
    q=P['joint']; pts=[at(p) for p in q['arc']]
    d='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    f,b=pts[-1],pts[0]; m=pts[len(pts)//2]
    dots=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{ORG}" stroke="#fff" stroke-width="2"/>' for x,y in (at(q[k]) for k in('j2','j3')))
    return f'<path d="{d}" fill="none" stroke="{ORG}" stroke-width="2.5" {both(ORG)}/>'+dots+tag(b[0]-4,m[1]+8,'動かせる範囲',ORG)+T(f[0],f[1]+20,'+90°',14,ORG,700,'middle')+T(b[0],b[1]+20,'-90°',14,ORG,700,'middle')
def sensor():
    q=P['sensor']; o,x,y=at(q['o']),at(q['x']),at(q['y'])
    return line(o,x,GRN,3,one(GRN))+line(o,y,GRN,3,one(GRN))+f'<circle cx="{o[0]:.1f}" cy="{o[1]:.1f}" r="5.5" fill="{GRN}" stroke="#fff" stroke-width="2"/>'+tag(x[0]-24,x[1]+2,'前',GRN)+tag(y[0]+22,y[1]+6,'左',GRN)+tag(o[0],o[1]-24,'位置と向き',GRN)
ROWS=[
 (BLUE,'/mobile_robot_info','走り方の仕様書','車輪の間隔・半径、最高速度',wheel,'wheel',
  [('/cmd_vel で走る',1,1),('走った位置を正しく計算する',0,1),('LLM が走らせる（move・turn）',0,1)]),
 (ORG,'/joint_info','関節の仕様書','関節の名前、動かせる範囲、速さの上限',joint,'joint',
  [('/joint_trajectory で動かす',1,1),('「アーム」タブにつまみを出す',0,1),('LLM が手・首・アームを動かす',0,1)]),
 (GRN,'/sensor_info','距離センサーの仕様書','センサーが付いている位置と向き',sensor,'sensor',
  [('/scan・/range の値を配る',1,1),('障害物の場所を正しく計算する',0,1),('LLM が障害物の手前で止まる',2,1)])]
def mark(x,y,v):
    if v==1: return f'<circle cx="{x}" cy="{y}" r="11" fill="{OK}"/><path d="M{x-5} {y} l4 4 l7 -8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    if v==2: return f'<path d="M{x} {y-9} L{x+10} {y+8} L{x-10} {y+8} Z" fill="none" stroke="#b7791f" stroke-width="2.4" stroke-linejoin="round"/>'
    return f'<path d="M{x-6} {y-6} l12 12 m0 -12 l-12 12" stroke="#9aa3af" stroke-width="2.6" stroke-linecap="round"/>'
VH=TOP+3*(RH+16)+92
o=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}" font-family="\'Hiragino Sans\',\'Noto Sans JP\',sans-serif"><defs>{mk(BLUE)}{mk(ORG)}{mk(GRN)}</defs><rect width="{VW}" height="{VH}" fill="#fff"/>',
 T(M,42,'お知らせは「許可証」ではなく「仕様書」',25,INK,700),
 T(M,72,'指令や測った値は、お知らせがなくても通る。',17,SUB),
 T(M,98,'お知らせが届くと、サーバーや画面が正しく計算したり、表示したりできるようになる。',17,SUB)]
for i,(c,topic,what,inside,draw,pic,feats) in enumerate(ROWS):
    y=TOP+i*(RH+16); b=base64.b64encode(open(pic+'.png','rb').read()).decode()
    o.append(f'<g transform="translate({M} {y})"><rect width="{VW-2*M}" height="{RH}" rx="14" fill="#fff" stroke="{LINE}" stroke-width="2"/><rect width="7" height="{RH-28}" y="14" rx="3" fill="{c}"/>')
    o.append(f'<image href="data:image/png;base64,{b}" x="{IX}" y="{IY-8}" width="{IW}" height="{IH}"/><g transform="translate(0 -8)">'+draw()+'</g>')
    X=372; W=VW-2*M-X-18
    o.append(T(X,42,what,21,INK,700)+T(X,68,topic,16,c,700)+T(X,96,'中身：'+inside,15.5,SUB))
    c1,c2=X+W-128,X+W-42
    o.append(f'<rect x="{X}" y="116" width="{W}" height="34" rx="8" fill="#f3f5f8"/>'+T(X+12,139,'できること',14.5,SUB,600)+T(c1,139,'届く前',14.5,SUB,600,'middle')+T(c2,139,'届いた後',14.5,c,700,'middle'))
    for k,(f,a,z) in enumerate(feats):
        yy=178+k*46
        o.append(T(X+12,yy+6,f,15.5,INK,700 if k==0 else 400)+mark(c1,yy,a)+mark(c2,yy,z)+(f'<line x1="{X}" x2="{X+W}" y1="{yy+23}" y2="{yy+23}" stroke="{LINE}"/>' if k<2 else ''))
    o.append('</g>')
y=TOP+3*(RH+16)+4
o+=[f'<rect x="{M}" y="{y}" width="{VW-2*M}" height="66" rx="12" fill="#f3f5f8"/>',
 T(M+18,y+28,'安全は、機器が自分で守る。範囲を超える角度は直し、走行の指令が途切れたら止まる。',16,INK,600),
 T(M+18,y+52,'△：センサーが決まった位置に付いているものとして計算するので、ずれることがある。',15,SUB),'</svg>']
open('p2.html','w').write('<body style="margin:0">'+'\n'.join(o)); print(VW,VH)
