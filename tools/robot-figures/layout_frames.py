"""Two figures drawn on the robot: where positions are measured from (frames.html)
and how an arm is written as a chain of joints (arm.html). Run in .work/."""
import base64, json, math
INK,SUB,LINE,BLUE,ORG,GRN,PANEL='#1f2937','#5b6472','#d9dee6','#2563eb','#d9600a','#0f8a5f','#eef1f4'
P=json.load(open('pts_frames.json'))
def T(x,y,s,size=16,c=INK,w=400,a='start'): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" font-weight="{w}" text-anchor="{a}">{s}</text>'
def L(a,b,c,w=2.5,more=''): return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{c}" stroke-width="{w}" {more}/>'
def mk(c): return f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
one=lambda c: f'marker-end="url(#a{c[1:]})"'; both=lambda c: f'marker-start="url(#a{c[1:]})" marker-end="url(#a{c[1:]})"'
def dot(p,c,r=5.5): return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="2"/>'
def tag(x,y,s,c,a='middle',size=14):
    w=sum(size if ord(ch)>0x2E7F else size*.6 for ch in s)+16; x0={'middle':x-w/2,'start':x,'end':x-w}[a]
    return f'<rect x="{x0:.0f}" y="{y-16:.0f}" width="{w:.0f}" height="23" rx="6" fill="#fff" stroke="{c}" stroke-width="1.5"/>'+T(x0+w/2,y+1,s,size,c,700,'middle')
def head(W,H,title,sub):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="\'Hiragino Sans\',\'Noto Sans JP\',sans-serif"><defs>{mk(INK)}{mk(BLUE)}{mk(ORG)}{mk(GRN)}</defs><rect width="{W}" height="{H}" fill="#fff"/>',
            T(26,42,title,24,INK,700),T(26,72,sub,16,SUB)]
def pic(name,x,y,w,h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}"/><image href="data:image/png;base64,{base64.b64encode(open(name,"rb").read()).decode()}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
def table(x,y,w,rows,col=0):
    """name in its colour, what it means under it"""
    o=[]
    for name,c,lines in rows:
        o.append(f'<rect x="{x}" y="{y+8}" width="5" height="{21*(len(lines)+1)+4}" rx="2" fill="{c}"/>')
        o.append(T(x+16,y+26,' '.join(name).replace('_ ','_'),15.5,c,700))
        for k,s in enumerate(lines): o.append(T(x+16,y+49+k*21,s,14.5))
        y+=21*(len(lines)+1)+22
    return o,y

# ── 1. frames: the robot from straight above, front up ──
W,H=900,640; X0,Y0,IW,IH=26,96,500,400; S=.24     # ortho scale of the render (m across)
def top(x,y): return X0+(.5-y/S)*IW, Y0+(.5-x*900/720/S)*IH
o=head(W,H,'位置と向きは、base_link から測る','前が x、左が y、左回りが正。長さは m、向きは rad')
o.append(pic('top.png',X0,Y0,IW,IH))
B=dict(front=.07,back=.075,left=.08,right=.08)          # BodySize.smabo (obstacles.dart)
a,b=top(B['front'],B['left']),top(-B['back'],-B['right'])
o.append(f'<rect x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0]-a[0]:.1f}" height="{b[1]-a[1]:.1f}" fill="none" stroke="{SUB}" stroke-width="2" stroke-dasharray="7 5" rx="4"/>')
O=top(0,0); xa=top(.085,0); ya=top(0,.085)
o.append(L(O,xa,'#fff',8)+L(O,ya,'#fff',8)+L(O,xa,INK,3.5,one(INK))+L(O,ya,INK,3.5,one(INK)))
r=48; arc=[(O[0]+r*math.sin(-math.radians(d)),O[1]-r*math.cos(math.radians(d))) for d in range(14,77,4)]
d_='M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in arc); o.append(f'<path d="{d_}" fill="none" stroke="#fff" stroke-width="7"/><path d="{d_}" fill="none" stroke="{INK}" stroke-width="2.5" {one(INK)}/>')
o.append(dot(O,INK,6)+tag(xa[0]+40,xa[1]+10,'x 前',INK)+tag(ya[0]-4,ya[1]-20,'y 左',INK)+tag(O[0]-50,O[1]-54,'+',INK))
o.append(tag(O[0]+66,O[1]+34,'base_link',INK))
wl,wr=top(-.021,.064),top(-.021,-.064); yy=top(-.064,0)[1]+30
o.append(L((wl[0],wl[1]+50),(wl[0],yy+8),BLUE,1.5)+L((wr[0],wr[1]+50),(wr[0],yy+8),BLUE,1.5)+L((wl[0],yy),(wr[0],yy),BLUE,2.5,both(BLUE))+tag((wl[0]+wr[0])/2,yy+24,'車輪の間隔',BLUE))
sp=top(.055,-.05); yaw=-35; e=(sp[0]+70*math.sin(-math.radians(yaw)),sp[1]-70*math.cos(math.radians(yaw)))
for d in(-14,14):
    q=(sp[0]+64*math.sin(-math.radians(yaw+d)),sp[1]-64*math.cos(math.radians(yaw+d))); o.append(L(sp,q,GRN,1.2,'stroke-dasharray="3 3"'))
o.append(L(sp,e,GRN,2.5,one(GRN))+dot(sp,GRN,7)+tag(sp[0]-14,sp[1]+30,'例: 距離センサー',GRN,'end'))
o.append(tag(b[0]-6,b[1]-12,'本体の端（body）',SUB,'end',13))
rows=[(['x・y'],GRN,['base_link から前・左への位置','/sensor_info、設定の lidar.x・y と','sensors の x・y']),
      (['yaw'],GRN,['向き。左回りが正','設定では yaw_deg（度）']),
      (['body','（front・back・left・right）'],SUB,['base_link から本体の端まで','障害物の手前で止まるのに使う']),
      (['dc.wheel_separation'],BLUE,['車輪の間隔（タイヤの中心どうし）','半径は dc.wheel_radius']),
      (['lidar.clockwise・angle_offset'],SUB,['LiDAR の生の角度を、','左回りが正の角度に直す'])]
t,yend=table(548,Y0-6,330,rows); o+=t
F_=max(yend,Y0+IH)+30
o.append(T(26,F_,'base_link は、本体の箱の底の中心。z は上。LiDAR は中心に付く（lidar.x・y が 0）。',15,SUB))
o.append(T(26,F_+24,'点線の枠は、body を書かないときにサーバーが使う smabo の大きさ。',15,SUB))
H=F_+50; o[0]=o[0].replace(f'viewBox="0 0 {W} 640" width="{W}" height="640"',f'viewBox="0 0 {W} {H}" width="{W}" height="{H}"').replace('height="640" fill','height="%d" fill'%H)
o.append('</svg>'); open('frames.html','w').write('<body style="margin:0">'+''.join(o)); print('frames',W,H)

# ── 2. the arm, from its right side, front to the right ──
W=900; X0,Y0,IW,IH=26,96,500,400
q=P['armside']; at=lambda p:(X0+p[0]*IW,Y0+p[1]*IH)
o=head(W,700,'アームの形は、base_link から関節を順にたどって書く','1 段ごとに xyz だけ進み、axis の周りに関節が回る。次の段は、回ったあとの向きで進む')
o.append(pic('armside.png',X0,Y0,IW,IH))
pts=[at(q[k]) for k in('o','j1','j2','j3','tip')]
for i,(a_,b_) in enumerate(zip(pts,pts[1:])): o.append(L(a_,b_,ORG,3.5,one(ORG)))
for i,p in enumerate(pts[1:4]): o.append(dot(p,ORG,7))
o.append(dot(pts[0],INK,6)+tag(pts[0][0]-12,pts[0][1]-14,'base_link',INK,'end'))
for i,(p,dx) in enumerate(zip(pts[1:],(-16,-16,-16,14))):
    o.append(tag(p[0]+dx,p[1]+6,'①②③④'[i],ORG,'end' if dx<0 else 'start'))
rows=[(['① arm_joint_1'],ORG,['xyz 0.010, 0, 0.105','axis z（縦の軸。左右に回す）']),
      (['② arm_joint_2'],ORG,['xyz 0, 0, 0.0365','axis y（前後に倒す。前に倒すと +）']),
      (['③ arm_joint_3'],ORG,['xyz 0, 0, 0.0515','axis y']),
      (['④ 手先'],ORG,['xyz 0.0125, 0.0012, 0.06745','関節なし（最後の段）'])]
t,yend=table(548,Y0-6,330,rows); o+=t
o.append(T(26,Y0+IH+34,'smabo の既定（smabo-esp32 の設定 arms）。URDF の joint の origin と axis と同じ意味。',15,SUB))
o.append(T(26,Y0+IH+58,'ハンドの開け閉め（arm_joint_4）は gripper_joint に書き、並びには入れない。',15,SUB))
H=Y0+IH+84; o[0]=o[0].replace('viewBox="0 0 900 700" width="900" height="700"',f'viewBox="0 0 900 {H}" width="900" height="{H}"').replace('height="700" fill',f'height="{H}" fill')
o.append('</svg>'); open('arm.html','w').write('<body style="margin:0">'+''.join(o)); print('arm',W,H)
