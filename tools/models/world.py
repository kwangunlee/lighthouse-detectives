import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *;import random,math
S=75.;N=201;rng=random.Random(11)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def nz(x,z,s,seed):
    p=np.stack([x*s+50,np.zeros_like(x)+seed*3.3,z*s+50],-1).astype(np.float32);return noise(p,1,seed)-.5
def fbm(x,z,s,seed):return nz(x,z,s,seed)+.5*nz(x,z,s*2.1,seed+1)+.25*nz(x,z,s*4.3,seed+2)
def seg(x,z,P):
    d=np.full(x.shape,1e9)
    for (ax,az),(bx,bz) in zip(P[:-1],P[1:]):
        ux,uz=bx-ax,bz-az;t=np.clip(((x-ax)*ux+(z-az)*uz)/(ux*ux+uz*uz),0,1);d=np.minimum(d,np.hypot(x-ax-t*ux,z-az-t*uz))
    return d
def curve(P,n=8):
    P=[P[0]]+list(P)+[P[-1]];o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n;o.append(tuple(.5*(2*P[i][j]+(P[i+1][j]-P[i-1][j])*t+(2*P[i-1][j]-5*P[i][j]+4*P[i+1][j]-P[i+2][j])*t*t+(3*P[i][j]-P[i-1][j]-3*P[i+1][j]+P[i+2][j])*t**3) for j in(0,1)))
    return o+[P[-2]]
RIVER=curve([(14.6,-27),(14.8,-18),(18,-8),(19,4),(17,16),(20,30),(26,48),(32,72)])
PATHS=[curve(p) for p in([(0,2),(1,16),(0,30),(-2,42),(-2,51)],[(0,2),(-12,2),(-26,2.5),(-42,2)],[(0,2),(3,-12),(1,-24),(4,-38)],[(0,2),(10,4),(19,4),(28,3),(38,9),(43,16)],[(28,3),(27,-6),(26,-13)],[(-9,1),(-14,-12),(-21,-20),(-28,-27)],[(0,2),(7,-5)],[(-2,42),(-12,40)],[(-2,42),(10,41)])]
def edge(x,z):a=np.arctan2(x,z);return 57+4*np.sin(3*a+.6)+2.5*np.sin(5*a+2)
def H(x,z):
    r=np.hypot(x,z);t=r-edge(x,z);h=1.35-4.9*ss(-13,11,t)
    d=np.hypot(x-4,z+43);a=np.abs(np.arctan2(x-4,z+43));w=14.5+15*(1-ss(.12,.75,a));h=h+6.0*(1-ss(9.5,w,d))*ss(6,-3,t)
    h=h+3.4*np.exp(-((x-29)**2+(z+20)**2)/190)*ss(4,-8,t)+2.4*np.exp(-((x+30)**2+(z+28)**2)/240)*ss(4,-8,t)
    path=np.min([seg(x,z,p) for p in PATHS],0);flat=np.minimum(ss(8,12,np.hypot(x,z-2)),ss(1.5,4.5,path));h=h+.55*fbm(x,z,.11,1)*flat*ss(3,-6,t)
    rd=seg(x,z,RIVER);h=h-(h+1.5)*(1-ss(2.0,5.2,rd));dx,dz=x-10.5,z+10.5;cs,sn=math.cos(-.72),math.sin(-.72);q=np.hypot(np.maximum(np.abs(dx*cs-dz*sn)-2.7,0),np.maximum(np.abs(dx*sn+dz*cs)-2.4,0));k=1-ss(.5,1.9,q);h=h+(1.38-h)*k
    for bx in(13.3,24.7):
        k=1-ss(1.1,2.5,np.hypot(x-bx,z-4));h=h+(1.35-h)*k
    return h
g=np.linspace(-S,S,N);X,Z=np.meshgrid(g,g);h=H(X,Z).astype(np.float32)
# ------- layout -------
I=[];C=[] # instances [name,x,z,ry,scale,dy], colliders
def put(n,x,z,ry=0,s=1,dy=0,r=0,box=None):
    I.append([n,round(x,2),round(z,2),round(ry,3),round(s,2),dy]);
    if r:C.append([round(x,2),round(z,2),r])
    if box:C.append([round(x,2),round(z,2),box[0],box[1],round(ry,3)])
HX=[-42.5,-35.8,-29.1,-22.4,-15.7]
HN=[('h1',0),('h2',0),('h3',0),('h5',0),('h4',0)]
for (n,_),x in zip(HN,HX):put(n,x,-5.2-.5*math.sin((x+29)*.3),0,1,0,box=(2.5,2.3))
put('office',10.5,-10.5,-.72,1,0,box=(2.9,2.6));put('h4',-13,31,.6,1,0,box=(2.3,2.4));put('h2',11.5,30,-.6,1,0,box=(2.2,2.2));put('h3',35.5,-9.5,-.9,1,0,box=(2.7,2.2));put('h5',-12,15,1.1,1,0,box=(2.4,2.2))
put('lighthouse',4,-46,0,1,0,r=3.1);put('fountain',0,2,0,1,0,r=2.65);put('mill',37.5,-25,-.7,1,0,r=2.1);put('cave',48.5,17,-1.45,1.05,-.1)
C+=[[49,12.2,2.3],[49.5,22.2,2.5],[52.5,17,3.4],[46.6,14.0,1.1],[46.9,20.3,1.1]]
put('bell',-7.4,-5.6,.5,1,0,r=.9);put('sign',5.6,6.8,.3,1,0,r=.3);put('sign',26.3,5.4,-.6,1,0,r=.3);put('sign',-9.8,-2.4,.8,1,0,r=.3)
put('stall',-9.5,37.6,.25,1,0,box=(1.7,.9));put('stall2',8.5,38,-.3,1,0,box=(1.7,.9));put('arch',.4,24.5,0,1,0);C+=[[-1.6,24.5,.4],[2.4,24.5,.4]]
put('pier',-2,48.5,0,1,0);put('bridge',19,4,0,1,0)
for x,z,a in((3.4,58,.1),(-7,56,-.25),(17.5,49.5,1.2)):put('boat',x,z,a,1,-.45 if z>54 else .0,r=1.3 if z<54 else 0)
for x,z,a in((4.6,-2.6,-.75),(-4.8,-2.4,.8),(5.2,6.4,-2.3)):put('bench',x,z,a,1,0,r=.75)
for x,z,a in((-12.6,39,.2),(-12.2,38.1,.5),(11.6,38.6,-.2),(12.4,37.8,.4),(1,50.2,.3),(-28.5,-35,.6)):put('crate',x,z,a,1,0,r=.5)
for x,z in((-6.6,38.6),(-6.1,37.8),(5.6,39),(14,-7.6),(-4.8,49.6)):put('barrel',x,z,rng.random()*3,1,0,r=.42)
for x in HX:put('mailbox',x-2.3,-1.0,0,1,0,r=.25)
for p,st in((PATHS[0],7),(PATHS[1],8),(PATHS[2],8),(PATHS[3],8),(PATHS[5],9),(PATHS[4],8)):
    acc=5.;L=0
    for (ax,az),(bx,bz) in zip(p[:-1],p[1:]):
        l=math.hypot(bx-ax,bz-az);acc+=l
        if acc>st and math.hypot(bx,bz-2)>7.5 and not(14<bx<24 and abs(bz-4)<4):
            acc=0;L=1-L;s=1 if L else -1;nx,nzz=-(bz-az)/l,(bx-ax)/l;x,z=bx+nx*s*2.1,bz+nzz*s*2.1
            if all(math.hypot(x-c[0],z-c[1])>1.8+(c[2]) for c in C) and z<50:put('lamp',x,z,math.atan2(-nx*s,-nzz*s),1,0,r=.22)
for a in np.arange(4)*1.5708+.785:put('lamp',7.3*math.sin(a),2+7.3*math.cos(a),a,1,0,r=.22)
# garden
BED=(27,-20,7.2,4.6)
for i in range(7):
    if i!=3:put('fence',BED[0]-6.6+i*2.1+.2,BED[1]+4.0,0,1,0)
    put('fence',BED[0]-6.6+i*2.1+.2,BED[1]-4.2,0,1,0)
for i in range(4):put('fence',BED[0]-7.5,BED[1]-3.1+i*2.05,1.571,1,0);put('fence',BED[0]+7.3,BED[1]-3.1+i*2.05,1.571,1,0)
C+=[[BED[0]-4.2,BED[1]+4.0,3.1,.12,0],[BED[0]+4.3,BED[1]+4.0,3.1,.12,0],[BED[0],BED[1]-4.2,7.4,.12,0],[BED[0]-7.5,BED[1],.12,4.1,0],[BED[0]+7.3,BED[1],.12,4.1,0]]
for x,z,s in((-31,-31,1.3),(-25.5,-33.5,1.0),(-35,-25,1.1),(39,-4,.9)):put('mush',x,z,rng.random()*6,s,0)
for x,z in((-20,-30),(-17.5,-27),(-22.5,-25.5)):put('mound',x,z,rng.random()*6,1,0,r=.9)
RES=[(x,z,r) for x,z,r in((0,2,9),(27,-20,9),(-29,1,5),(-29,-2,4),(44,16,6),(-28,-28,3.5),(4,-36,5),(9,-5,3.5),(39,-4,2.5),(-25.5,-33.5,2.2),(-31,-31,2.4),(-35,-25,2.2),(-2,44,5),(-2,51,3.2),(-2,55,3.2),(-26,6,5))]
def free(x,z,m,pm=1.9):
    a=np.array(x),np.array(z)
    if min(float(seg(*a,p)) for p in PATHS)<pm or float(seg(*a,RIVER))<4.6:return False
    for c in C:
        rr=c[2] if len(c)==3 else max(c[2],c[3])*1.25
        if math.hypot(x-c[0],z-c[1])<rr+m:return False
    return all(math.hypot(x-a_,z-b_)>r_+m*.5 for a_,b_,r_ in RES)
TR=[];nt=0;tries=0
while nt<118 and tries<20000:
    tries+=1;x,z=rng.uniform(-58,58),rng.uniform(-58,58);t=float(np.hypot(x,z)-edge(np.array(x),np.array(z)));hh=float(H(np.array([x]),np.array([z]))[0])
    forest=math.hypot(x+30,z+28)<19
    if t>-3 or hh<.35:continue
    if t>-9:
        if rng.random()>.35:continue
        n='palm' if hh<1.2 else 'pine'
    elif forest:n=rng.choice(['pine','pine','tree1','tree2'])
    else:
        if rng.random()>.42:continue
        n=rng.choice(['tree1','tree1','tree2','tree3','tree3'])
    gap=2.6 if forest else 4.2
    if not free(x,z,1.5) or any(math.hypot(x-a,z-b)<gap for a,b in TR):continue
    TR.append((x,z));nt+=1;put(n,x,z,rng.random()*6.28,rng.uniform(.85,1.25),-.08,r=.42)
def scat(names,cnt,m,smin,smax,beach=None,r=0,pm=1.3):
    k=0;t_=0
    while k<cnt and t_<9000:
        t_+=1;x,z=rng.uniform(-60,60),rng.uniform(-60,60);t=float(np.hypot(x,z)-edge(np.array(x),np.array(z)));hh=float(H(np.array([x]),np.array([z]))[0])
        if beach is True and not(-.5<hh<.9 and t>-10):continue
        if beach is False and(hh<1.0 or t>-8):continue
        if free(x,z,m,pm):k+=1;s=rng.uniform(smin,smax);put(rng.choice(names),x,z,rng.random()*6.28,s,-.05*s,r=r*s if r else 0)
scat(['bush'],46,.8,.8,1.3,False,r=.55);scat(['rock1','rock2'],22,.6,.5,1.2,False,r=.8);scat(['rock3'],26,.3,.5,1.5,True,r=.8);scat(['fl1','fl2','fl3','fl4'],210,.0,1.0,1.7,False,pm=1.1)
# shells: reachable and spread out
SH=[];ttt=0
fixed=[(-29,8),(-45,-2),(-31.0,-31.0),(-25.5,-33.5),(39,-4),(5.6,-13.5),(-12.2,-6.4),(4,-50.5),(-2,64),(19,4),(44.5,24),(37.5,-29),(-35,-25),(-13,35),(0,-5),(8,43),(-38,6),(30,-27)]
for x,z in fixed:SH.append([x,z])
while len(SH)<50 and ttt<9000:
    ttt+=1;x,z=rng.uniform(-60,60),rng.uniform(-60,60);hh=float(H(np.array([x]),np.array([z]))[0])
    if hh<.0 or hh>7 or not free(x,z,.5,0) or any(math.hypot(x-a,z-b)<7 for a,b in SH):continue
    SH.append([round(x,1),round(z,1)])
for x,z in((30,60),(-20,62),(62,2),(-62,10),(40,50),(10,68)):SH.append([x,z,1]) # in the sea, for the swimmer
# ------- paint -------
T=2048;g=(np.arange(T)+.5)/T*2*S-S;X2,Z2=np.meshgrid(g.astype(np.float32),g.astype(np.float32))
hh=H(X2,Z2);e=2*S/T;gy,gx=np.gradient(hh,e);slope=np.sqrt(gx*gx+gy*gy);n1=fbm(X2,Z2,.09,5);n2=fbm(X2,Z2,.45,9);n3=fbm(X2,Z2,2.6,13)
lerp=lambda a,b,t:a+(b-a)*t[...,None]
col=lerp(hexc('#6fb544'),hexc('#8fcb52'),np.clip(.5+n1*1.1,0,1));col=lerp(col,hexc('#5aa23f'),np.clip(n2*1.3,0,1)*.7);col=lerp(col,hexc('#b9d968'),np.clip(-n2*1.2-.15,0,1)*.6)
fo=np.exp(-((X2+30)**2+(Z2+28)**2)/330);col=lerp(col,hexc('#4b8f45'),fo*.6);col*=(1+n3*.22)[...,None]
pd=np.min([seg(X2,Z2,p) for p in PATHS],0)+n2*.55+n3*.25;pm=1-ss(1.05,1.45,pd);grass=np.ones_like(hh)
pc=lerp(hexc('#dcb983'),hexc('#c79c66'),np.clip(.5+n2*1.2,0,1));pc*=(1+n3*.35)[...,None]
col=lerp(col,col*.72,(1-ss(1.3,2.1,pd))*.8);col=lerp(col,pc,pm);grass*=1-(1-ss(1.3,1.9,pd))
# pebbles
cx,cz=np.floor(X2/.42),np.floor(Z2/.42);rx=np.modf(np.abs(np.sin(cx*127.1+cz*311.7)*43758.5))[0];rz=np.modf(np.abs(np.sin(cx*269.5+cz*183.3)*43758.5))[0];dd=np.hypot(X2/.42-cx-.25-.5*rx,Z2/.42-cz-.25-.5*rz);pb=(dd<.10+.14*rx)&(rz>.62);col=lerp(col,hexc('#efd9b0')*(.85+.2*rx)[...,None],pb*pm*.85)
# plaza
pr=np.hypot(X2,Z2-2);ang=np.arctan2(X2,Z2-2);ring=np.floor(pr/.62);cnt=np.maximum(6,np.round(ring*7));u=ang/6.28318*cnt+ring*.5;f=np.modf(u+1000)[0];g1=np.minimum(np.minimum(f,1-f)*6.28318*pr/cnt,np.minimum(np.modf(pr/.62)[0],1-np.modf(pr/.62)[0])*.62)
rs=np.modf(np.abs(np.sin(ring*91.7+np.floor(u+1000)*47.3)*4375.5))[0];sc=lerp(hexc('#e9dcc4'),hexc('#cdb99b'),rs);sc=lerp(sc,hexc('#e7b9a0'),(ring%4==2)*.55);sc=lerp(hexc('#a08e74'),sc,ss(.02,.07,g1));sc*=(1+n3*.12)[...,None];pz=1-ss(7.9,8.3,pr+n3*.3);col=lerp(col,sc,pz);grass*=ss(8.3,8.9,pr)
# sand & rock
sm=1-ss(.72,1.02,hh+n2*.28);sa=lerp(hexc('#f4deaa'),hexc('#e8c98c'),np.clip(.5+n1,0,1));sa*=(1+.035*np.sin(hh*46+n2*5)+n3*.08)[...,None];sa=lerp(sa,hexc('#c9a56f'),1-ss(.02,.30,hh));sa=lerp(sa,hexc('#7fb9a8'),(1-ss(-1.6,-.1,hh))*.55);col=lerp(col,sa,sm);grass*=ss(.95,1.2,hh+n2*.28)
rm=ss(.75,1.15,slope+n2*.3)*(hh>.3);ro=lerp(hexc('#a49a92'),hexc('#7f7780'),np.clip(.5+.5*np.sin(hh*5+n2*6),0,1));ro*=(1+n3*.3)[...,None];col=lerp(col,ro,rm);grass*=1-np.clip(rm*2,0,1)
rd=seg(X2,Z2,RIVER);col=lerp(col,hexc('#b7a27b')*(1+n3*.4)[...,None],(1-ss(2.9,3.7,rd+n2*.5))*(hh>-.2));grass*=ss(3.6,4.4,rd+n2*.5)
# beds
for bz in(-2.1,0.1,2.2):
    q=np.maximum(np.abs(X2-BED[0])-6.4,np.abs(Z2-BED[1]-bz)-.62)+n3*.12;m=1-ss(-.04,.08,q);fur=(.85+.2*np.sin((Z2-BED[1])*22))[...,None];col=lerp(col,hexc('#8f5f3c')*fur,m);col=lerp(col,col*.75,(1-ss(.0,.35,np.abs(q)))*.5*(1-m));grass*=1-(1-ss(.0,.3,q))
# soft contact shade
sh=np.ones_like(hh)
def shade(x,z,r,a):
    r2=r*1.7;x0,x1,z0,z1=[int(np.clip((v+S)/(2*S)*T,0,T)) for v in(x-r2,x+r2,z-r2,z+r2)];d=np.hypot(X2[z0:z1,x0:x1]-x,Z2[z0:z1,x0:x1]-z);sh[z0:z1,x0:x1]*=1-a*(1-ss(r*.35,r2,d))
for n,x,z,ry,s,dy in I:
    if n in('tree1','tree2','tree3','pine'):shade(x,z,1.5*s,.38)
    elif n in('palm',):shade(x,z,.8,.3)
    elif n in('bush','rock1','rock2','rock3','mush','barrel','crate','bench','mound'):shade(x,z,.85*s,.4)
for c in C:
    if len(c)==5 and min(c[2],c[3])>.5:
        q_=rot(0,c[4],0);dx,dz=X2-c[0],Z2-c[1];lx=dx*math.cos(c[4])-dz*math.sin(c[4]);lz=dx*math.sin(c[4])+dz*math.cos(c[4]);q=np.hypot(np.maximum(np.abs(lx)-c[2]+.25,0),np.maximum(np.abs(lz)-c[3]+.25,0));sh*=1-.5*(1-ss(0,1.1,q));grass*=ss(.1,.5,q)
    elif len(c)==3 and c[2]>1.5:shade(c[0],c[1],c[2]+.6,.45)
col=col*(sh[...,None]+(1-sh[...,None])*V(.25,.3,.45)*.8)
gm=np.array(Image.fromarray((np.clip(grass,0,1)*255).astype(np.uint8)).resize((256,256),Image.BOX))
b=io.BytesIO();Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).save(b,'JPEG',quality=84)
mm=lerp(col,hexc('#3fb4d8'),(hh<.02)*1.);mm=lerp(mm,hexc('#ffffff'),((hh>-.25)&(hh<.06))*.6);m=Image.fromarray((np.clip(mm*1.05,0,1)*255).astype(np.uint8)).resize((512,512),Image.LANCZOS);b2=io.BytesIO();m.save(b2,'JPEG',quality=85)
p=Pack();p.h=dict(S=S,N=N,lo=-4.0,hi=9.0,h=p.put(np.round((np.clip(h,-4,9)+4)/13*65535).astype(np.uint16)),grass=p.put(gm),img=p.put(b.getvalue()),map=p.put(b2.getvalue()),inst=I,col=C,shells=SH,river=[[round(a,1),round(b_,1)] for a,b_ in RIVER],hx=HX)
p.save('/home/claude/v2/world.bin');m.save('/home/claude/shots/map.png');from collections import Counter;print(Counter(i[0] for i in I),len(SH),len(C))
