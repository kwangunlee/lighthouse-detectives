import sys;sys.path.insert(0,'/home/claude/m')
from sdf import *;import math,pickle,random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
# ---------- soft (SDF) props with vertex colours ----------
def soft(M,lo,hi,step,tris,ao=1.0,smooth=0,fur=.5):
    M.fur=fur;n=[int((hi[i]-lo[i])/step)+1 for i in range(3)];ax=[lo[i]+np.arange(n[i])*step for i in range(3)]
    D=np.empty(n,np.float32);Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):D[i]=M.d(np.stack([np.full_like(Y,x),Y,Z],-1).astype(np.float32))
    v,f,_,_=marching_cubes(D,0,spacing=(step,)*3);v=v+np.array(lo)
    me=bpy.data.meshes.new('x');me.from_pydata(v.tolist(),[],f[:,::-1].tolist());ob=bpy.data.objects.new('x',me);bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    m=ob.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/len(f));bpy.ops.object.modifier_apply(modifier='d')
    me=ob.data;me.calc_loop_triangles();P=np.array([q.co[:] for q in me.vertices],np.float32);I=np.array([t.vertices[:] for t in me.loop_triangles],np.int32);bpy.data.objects.remove(ob)
    e=step
    def grad(p):
        g=np.stack([M.d(p+V(*(e if j==i else 0 for j in range(3))))-M.d(p-V(*(e if j==i else 0 for j in range(3)))) for i in range(3)],-1);return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
    N=grad(P);a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]]
    if (np.cross(b-a,c-a)*N[I[:,0]]).sum()<0:I=I[:,::-1]
    ds=M.dists(P);w=np.exp(-(ds-ds.min(-1,keepdims=True))/(step*.5));w/=w.sum(-1,keepdims=True);col=w@np.stack([z['c'] for z in M.parts]);near=ds.argmin(-1)
    for pt in M.paints:
        k=np.clip(.5-pt['f'](P)/(2*pt['s']),0,1)*pt['a']
        if pt['ids']:k=k*np.isin(near,[j for j,z in enumerate(M.parts) if z['id'] in pt['ids']])
        col=col+(pt['c']-col)*k[:,None]
    S=max(hi[i]-lo[i] for i in range(3));col=col*(1+(noise(P,9/S,3)-.5)[:,None]*.28*fur*2)
    o=np.zeros(len(P),np.float32)
    for h,wt in((.03,.8),(.08,.8),(.18,.6)):h*=S/1.6;o+=wt*np.clip(h-M.d(P+N*h),0,None)/h
    o=np.clip(1-o*.5*ao,.2,1)[:,None];col=col*(o+(1-o)*V(.25,.22,.35));col*=1+.10*N[:,1:2]
    print(M.n,len(P),'v',len(I),'t',flush=True);return dict(name=M.n,p=P,n=N,i=I,c=np.clip(col,0,1))
# ---------- hard-surface builder ----------
class Hard:
    def __init__(s,name):s.n=name;s.obs=[];s.col=[];random.seed(name)
    def _o(s,me,col,M,bev=0,seg=2,var=0):
        ob=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(ob)
        if bev:
            m=ob.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=.6
            dg=bpy.context.evaluated_depsgraph_get();me2=bpy.data.meshes.new_from_object(ob.evaluated_get(dg));ob.modifiers.clear();ob.data=me2;me=me2
        P=np.array([v.co[:] for v in me.vertices],np.float32);P=P@M[0].T+M[1];me.calc_loop_triangles();I=np.array([t.vertices[:] for t in me.loop_triangles],np.int32)
        # smooth by angle
        fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);ar=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12;fu=fn/ar
        adj=[[] for _ in P]
        for t,tr in enumerate(I):
            for q in tr:adj[q].append(t)
        out={};NP=[];NN=[];NI=np.empty_like(I);cs=math.cos(.9)
        for t,tr in enumerate(I):
            for k,q in enumerate(tr):
                A=adj[q];n=fn[[x for x in A if fu[x]@fu[t]>cs]].sum(0);n=n/(np.linalg.norm(n)+1e-12);key=(q,)+tuple(np.round(n,2))
                if key not in out:out[key]=len(NP);NP.append(P[q]);NN.append(n)
                NI[t,k]=out[key]
        c=hexc(col)*(1+(random.random()-.5)*var);s.obs.append((np.array(NP,np.float32),np.array(NN,np.float32),NI,np.tile(c,(len(NP),1)).astype(np.float32)))
        bpy.data.objects.remove(ob);return s
    def _m(s,c,R):return (np.eye(3,dtype=np.float32) if R is None else R,V(*c))
    def box(s,c,sz,col,bev=.03,R=None,var=0,taper=1,seg=2):
        x,y,z=[q/2 for q in sz];t=taper;v=[(-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z),(-x*t,y,-z*t),(x*t,y,-z*t),(x*t,y,z*t),(-x*t,y,z*t)]
        f=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];me=bpy.data.meshes.new('b');me.from_pydata(v,[],f);return s._o(me,col,s._m(c,R),bev,seg,var)
    def prism(s,pts,z0,z1,col,c=(0,0,0),R=None,bev=.02,var=0):
        n=len(pts);v=[(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts];f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        me=bpy.data.meshes.new('p');me.from_pydata(v,[],f);return s._o(me,col,s._m(c,R),bev,2,var)
    def lathe(s,prof,col,c=(0,0,0),R=None,n=24,var=0,a0=0,a1=6.28318):
        full=a1-a0>6.28;m=n if full else n+1;v=[];f=[]
        for r,y in prof:
            for i in range(m):a=a0+(a1-a0)*i/n;v.append((r*math.sin(a),y,r*math.cos(a)))
        for j in range(len(prof)-1):
            for i in range(n):
                k=(i+1)%m if full else i+1;q=(j*m+i,j*m+k,(j+1)*m+k,(j+1)*m+i)
                if prof[j][0]<1e-6:q=(q[0],q[2],q[3])
                elif prof[j+1][0]<1e-6:q=(q[0],q[1],q[2])
                f.append(q)
        me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);return s._o(me,col,s._m(c,R),0,2,var)
    def cyl(s,c,r,h,col,R=None,n=20,r2=None,b=.03,var=0):
        r2=r if r2 is None else r2;b=min(b,r*.5,r2*.5,h*.3);return s.lathe([(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r2,h/2-b),(r2-b,h/2),(0,h/2)],col,c,R,n,var)
    def ball(s,c,r,col,sc=(1,1,1),n=14,R=None,var=0):
        k=n//2;M=np.diag(V(*sc));M=M if R is None else R@M;return s.lathe([(r*math.sin(math.pi*i/k),-r*math.cos(math.pi*i/k)) for i in range(k+1)],col,c,M,n,var)
    def ring(s,c,r,t,col,R=None,n=24,m=8,a0=0,a1=6.28318):
        pr=[(r+t*math.cos(6.28318*i/m),t*math.sin(6.28318*i/m)) for i in range(m+1)];return s.lathe(pr,col,c,R,n,0,a0,a1)
    def done(s,ground=True,ao=True,dist=1.3,sub=.9,k=.95):
        kk=k
        P=[];N=[];I=[];C=[];o=0
        for p,n,i,c in s.obs:P.append(p);N.append(n);I.append(i+o);C.append(c);o+=len(p)
        P=np.concatenate(P);N=np.concatenate(N);I=np.concatenate(I);C=np.concatenate(C)
        # split long triangles so the shading has room
        for _ in range(3):
            a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]];L=np.stack([np.linalg.norm(b-a,axis=1),np.linalg.norm(c-b,axis=1),np.linalg.norm(a-c,axis=1)],1);big=L.max(1)>sub*1.6
            if not big.any():break
            keep=I[~big];nI=[];ed={};P=list(P);N=list(N);C=list(C)
            def mid(i,j):
                k=(min(i,j),max(i,j))
                if k not in ed:ed[k]=len(P);P.append((P[i]+P[j])/2);q=N[i]+N[j];N.append(q/(np.linalg.norm(q)+1e-9));C.append((C[i]+C[j])/2)
                return ed[k]
            for t,l in zip(I[big],L[big]):
                e=int(l.argmax());i,j,k=t[e],t[(e+1)%3],t[(e+2)%3];m=mid(i,j);nI+=[(i,m,k),(m,j,k)]
            I=np.concatenate([keep,np.array(nI,np.int32)]);P=np.array(P,np.float32);N=np.array(N,np.float32);C=np.array(C,np.float32)
        if ao:
            T=BVHTree.FromPolygons(P.tolist(),I.tolist());rng=np.random.RandomState(1);H=rng.normal(size=(36,3));H/=np.linalg.norm(H,axis=1,keepdims=True);occ=np.ones(len(P),np.float32)
            for k in range(len(P)):
                n=N[k];o=Vector(P[k]+n*.02);h=0;w=0
                for d in H:
                    z=d@n;dd=d if z>0 else d-2*z*n;z=abs(z);w+=z
                    if ground and dd[1]<0 and o.y/-dd[1]<dist:h+=z*(1-o.y/-dd[1]/dist)*.8;continue
                    q=T.ray_cast(o,Vector(dd),dist)
                    if q[0] is not None:h+=z*(1-q[3]/dist*.7)
                occ[k]=1-h/w if w>0 else 1
            o=np.clip(occ,0,1)[:,None]**1.15;o=1-(1-o)*kk;C=C*(o+(1-o)*V(.30,.24,.34)*.95)
        N=np.nan_to_num(N);C=C*(1+.05*N[:,1:2])
        print(s.n,len(P),'v',len(I),'t',flush=True);return dict(name=s.n,p=P,n=N,i=I,c=np.clip(C,0,1))
OUT={}
def save(m):OUT[m['name']]=m
# ---------- houses ----------
def house(name,w,d,h,rh,wall,roof,door,trim='#fff3dc',beam='#8a5b3c',style=0,lo=False):
    H=Hard(name);G=Hard(name+'_g');ov=.38
    if lo:
        ob=H.box;H.box=lambda c,sz,col,bev=0,R=None,var=0,taper=1,seg=1:ob(c,sz,col,0,R,var,taper,seg);opr=H.prism;H.prism=lambda p,a,b,col,c=(0,0,0),R=None,bev=0,var=0:opr(p,a,b,col,c,R,0,var);oc=H.cyl;H.cyl=lambda c,rr,hh,col,R=None,n=8,r2=None,b=.03,var=0:oc(c,rr,hh,col,R,6,r2,b,var);obl=H.ball;H.ball=lambda c,rr,col,sc=(1,1,1),n=6,R=None,var=0:obl(c,rr,col,sc,4,R,var);H.ring=lambda *a,**k:H
    H.box((0,.16,0),(w+.24,.42,d+.24),'#a49c94',.08)
    for s in(1,-1):
        for i in range(int((w+.2)/.55)):H.box((-w/2+.2+i*.55,.2+.02*(i%2),s*(d/2+.12)),(.5,.26,.1),'#b8afa4',.05,var=.18)
    H.box((0,h/2+.3,0),(w,h,d),wall,.06);H.prism([(-w/2,0),(w/2,0),(0,rh)],-d/2,d/2,wall,(0,h+.3,0),bev=.02)
    for sx in(1,-1):
        for sz in(1,-1):H.box((sx*w/2,h/2+.3,sz*d/2),(.2,h,.2),beam,.04)
    for sz in(1,-1):
        H.box((0,h+.3,sz*(d/2+.02)),(w+.12,.18,.14),beam,.04)
        if style%2==0:
            for sx in(1,-1):H.box((sx*w*.25,h+.3+rh*.24,sz*(d/2+.02)),(.12,rh*.62,.1),beam,.03,rot(0,0,sx*.5))
    L=math.hypot(w/2+ov,rh*(w/2+ov)/(w/2));a=math.atan2(rh,w/2);rows=max(6,int(L/.42));cols=int((d+2*ov)/.44)
    for s in(1,-1):
        R=rot(0,0,-s*a);ux=V(s*math.cos(a),-math.sin(a),0);nx=V(s*math.sin(a),math.cos(a),0);top=V(0,h+.3+rh,0)
        c=top+ux*L/2+nx*.04;H.box(tuple(c),(L,.10,d+2*ov),beam,.02,R)
        for r in range(rows):
            for k in range(cols):
                t=(r+.5)*L/rows;z=-(d/2+ov)+(k+.5+(.5 if r%2 else 0))*(d+2*ov)/cols
                ww=(d+2*ov)/cols*.96
                if r%2 and k==cols-1:continue
                c=top+ux*(t+.02)+nx*(.145+.012*random.random())+V(0,0,z);H.box(tuple(c),(L/rows*1.16,.075,ww),roof,.028,rot(0,0,-s*(a-.085)),var=.20,seg=1)
    for k in range(int((d+2*ov)/.42)):H.cyl((0,h+.3+rh+.17,-(d/2+ov)+.22+k*.42),.15,.44,roof,rot(1.5708,0,0),n=10,var=.14)
    # door
    dx=-w*.2 if w>3.2 else 0;z=d/2;dw=.98;dh=1.5
    pts=lambda W,Hh:[(-W/2,0),(W/2,0)]+[(W/2*math.cos(t),Hh+W/2*math.sin(t)) for t in np.linspace(0,math.pi,9)]
    H.prism(pts(dw+.3,dh),0,.16,trim,(dx,.36,z-.02),bev=.03);H.prism(pts(dw,dh),0,.2,door,(dx,.36,z-.02),bev=.03)
    for x in(-.25,0,.25):H.box((dx+x,.36+dh*.52,z+.185),(.03,dh*1.0,.02),beam,0)
    H.ball((dx+.33,1.12,z+.24),.06,'#ffd23f',n=10);G.prism(pts(.34,.06),0,.03,'#ffffff',(dx,.36+dh*.86,z+.18),bev=0);H.ring((dx,.36+dh*.95,z+.2),.21,.03,trim,rot(1.5708,0,0),n=14,m=6)
    for i in range(2):H.box((dx,.1+.12*(1-i),z+.5-.24*(1-i)+.1*i),(1.5,.2,.5),'#b8afa4',.05)
    H.box((dx+.78,1.95,z+.12),(.07,.07,.24),'#3a3f4a',.02);H.cyl((dx+.78,1.78,z+.26),.10,.05,'#3a3f4a',n=8);G.ball((dx+.78,1.66,z+.26),.095,'#ffffff',n=10)
    def win(x,y,zz,ry=0,ww=.8,hh=.86,box=True):
        R=rot(0,ry,0);q=lambda a,b,c:tuple(R@V(a,b,c)+V(x,y,zz))
        H.box(q(0,0,0),(ww+.2,hh+.2,.12),trim,.035,R);G.box(q(0,0,.065),(ww,hh,.03),'#ffffff',0,R)
        H.box(q(0,0,.085),(.055,hh,.04),trim,.01,R);H.box(q(0,0,.085),(ww,.055,.04),trim,.01,R);H.box(q(0,-hh/2-.13,.1),(ww+.34,.09,.26),trim,.03,R)
        for s in(1,-1):H.box(q(s*(ww/2+.27),0,.04),(.32,hh+.12,.07),door,.02,R);[H.box(q(s*(ww/2+.27),t,.085),(.24,.03,.02),trim,0,R) for t in(-.28,-.1,.08,.26)]
        if box:
            H.box(q(0,-hh/2-.28,.2),(ww+.16,.2,.24),'#a8683c',.03,R)
            for i in range(7):c=['#ff5d6c','#ffd23f','#ffffff','#ff94c2'][i%4];H.ball(q(-ww/2+.06+i*ww/7.2,-hh/2-.12+.03*(i%2),.22),.085,'#4ea34e',n=8,var=.2);H.ball(q(-ww/2+.1+i*ww/7.2,-hh/2-.05+.04*(i%2),.25),.06,c,n=8)
    if w>3.2:win(w*.24,1.72,d/2)
    for s in(1,-1):win(s*w/2,1.72,0,s*1.5708)
    if h>3.4:win(-w*.2,h-.35,d/2,box=False,ww=.64,hh=.66);win(w*.24,h-.35,d/2,box=False,ww=.64,hh=.66)
    H.ring((0,h+.3+rh*.42,d/2+.05),.3,.05,trim,rot(1.5708,0,0),n=18,m=6);G.cyl((0,h+.3+rh*.42,d/2+.04),.28,.05,'#ffffff',rot(1.5708,0,0),n=16,b=.005)
    cx=w*.27;cy=h+.3+rh*.75;H.box((cx,cy,-d*.22),(.52,1.5,.52),'#b9654c',.03)
    for i in range(4):H.box((cx+(.1 if i%2 else -.1),cy-.1+i*.2,-d*.22+.27),(.26,.11,.03),'#cf7f63',.01,var=.2)
    H.box((cx,cy+.78,-d*.22),(.68,.14,.68),'#8d8580',.04);H.cyl((cx,cy+.94,-d*.22),.15,.3,'#d9825f',n=12)
    return H,G
def houses():
    for n,a in dict(h1=(4.2,3.8,2.5,2.0,'#ffe9c9','#e2543f','#3f8f8a'),h2=(3.6,3.6,3.9,1.9,'#cfe6f5','#3f6fb5','#d9573f'),h3=(4.6,3.6,2.4,2.2,'#ffd7c9','#3e9488','#8a5bb0'),h4=(3.8,4.0,2.6,2.3,'#fdf3e3','#e59a2f','#3a72c4'),h5=(4.0,3.6,3.7,1.8,'#ddd3f5','#7a55b5','#2f9a70')).items():
        H,G=house(n,*a,style=int(n[1]));save(H.done(dist=.9,sub=.42,k=.55));save(G.done(ao=False));H,G=house(n,*a,style=int(n[1]),lo=True);H.n=n+'_l';save(H.done(dist=.9,sub=1.2,k=.55))
    H,G=house('office',5.0,4.4,2.9,2.4,'#fff0c8','#1f6f9e','#e2543f',style=2)
    # big magnifier sign
    H.box((1.55,4.15,2.35),(.12,.12,.9),'#5b3a24',.03);R=rot(1.5708,0,0);H.ring((0,5.25,2.75),.78,.13,'#ffc21f',R,n=28);H.cyl((.86,4.28,2.75),.13,.95,'#8a4b2a',rot(0,0,.72),n=12);H.ball((.54,4.65,2.75),.16,'#ffc21f',n=10)
    G.cyl((0,5.25,2.75),.74,.05,'#ffffff',R,n=26,b=.01)
    H.box((.95,2.92,2.33),(2.1,.55,.12),'#8a5b3c',.05);H.box((.95,2.92,2.39),(1.9,.4,.06),'#fff3dc',.03)
    save(H.done(dist=.9,sub=.42,k=.55));save(G.done(ao=False))
    H,G=house('office',5.0,4.4,2.9,2.4,'#fff0c8','#1f6f9e','#e2543f',style=2,lo=True);H.n='office_l';save(H.done(dist=.9,sub=1.2,k=.55))
def lighthouse():
    H=Hard('lighthouse');G=Hard('lighthouse_g')
    for i in range(22):a=i*.286;r=3.0+.5*random.random();H.ball((r*math.sin(a),.15,r*math.cos(a)),.62+.35*random.random(),'#9aa0a8',(1,.75,1),n=8,var=.2)
    H.lathe([(3.1,0),(3.0,.7),(2.75,.9),(0,.95)],'#b6b0a8',n=32)
    n=7;r0=2.25;r1=1.45;h0=.9;h1=12.2
    for i in range(n):
        ya=h0+(h1-h0)*i/n;yb=h0+(h1-h0)*(i+1)/n;ra=r0+(r1-r0)*i/n;rb=r0+(r1-r0)*(i+1)/n;H.lathe([(ra+.03,ya),(ra+.03,ya+.04),(rb+.03,yb-.04),(rb,yb)],'#f2473c' if i%2 else '#fffaf0',n=36)
        H.ring((0,yb,0),rb+.02,.05,'#e6ddd0',n=36,m=6)
    H.lathe([(1.45,12.0),(1.75,12.3),(2.75,12.55),(2.8,12.75),(2.7,12.8),(0,12.8)],'#38506a',n=36)
    for i in range(20):a=i*.31416;H.cyl((2.58*math.sin(a),13.3,2.58*math.cos(a)),.035,1.0,'#fffaf0',n=6,b=.005)
    H.ring((0,13.8,0),2.58,.055,'#f2473c',n=40,m=8);H.ring((0,13.35,0),2.58,.03,'#fffaf0',n=40,m=6)
    H.cyl((0,13.0,0),1.35,.4,'#fffaf0',n=28)
    for i in range(8):a=i*.7854;H.box((1.25*math.sin(a),14.1,1.25*math.cos(a)),(.09,2.0,.09),'#38506a',.01,rot(0,a,0))
    H.ring((0,14.15,0),1.25,.03,'#38506a',n=32,m=6)
    H.lathe([(1.25,15.0),(1.6,15.1),(1.5,15.35),(1.0,15.95),(.35,16.4),(.12,16.6),(0,16.62)],'#f2473c',n=32);H.ball((0,16.8,0),.2,'#ffd23f');H.cyl((0,17.3,0),.03,.9,'#38506a',n=6,b=.005)
    G.lathe([(1.18,13.15),(1.18,15.05)],'#ffffff',n=32)
    pts=[(-.55,0),(.55,0)]+[(.55*math.cos(t),1.5+.55*math.sin(t)) for t in np.linspace(0,math.pi,9)];P2=[(x*1.3,y*1.1) for x,y in pts]
    H.prism(P2,0,.35,'#fff3dc',(0,.9,1.98));H.prism(pts,0,.45,'#2f6fb5',(0,.9,1.96));H.ball((.36,1.75,2.45),.07,'#ffd23f',n=10)
    for i in range(3):H.box((0,.78-.26*i,2.75+.35*i),(1.9,.28,.5),'#c4bcb0',.05)
    for y,a in((4.6,.4),(7.3,-.5),(9.9,.3)):
        r=r0+(r1-r0)*(y-h0)/(h1-h0);R=rot(0,a,0);c=V(r*math.sin(a),y,r*math.cos(a));H.cyl(tuple(c),.45,.22,'#fff3dc',R@rot(1.5708,0,0),n=18);G.cyl(tuple(c+R@V(0,0,.07)),.33,.14,'#ffffff',R@rot(1.5708,0,0),n=16,b=.01)
    save(H.done());save(G.done(ao=False))
def town():
    H=Hard('fountain');H.lathe([(2.5,0),(2.5,.55),(2.42,.66),(2.16,.66),(2.1,.55),(2.1,.25),(0,.25)],'#d9cfc0',n=40)
    for i in range(18):a=i*.349;H.box((2.5*math.sin(a),.3,2.5*math.cos(a)),(.74,.4,.12),'#e8dfd0',.05,rot(0,a,0),var=.1)
    H.lathe([(.5,.25),(.34,.6),(.28,1.1),(.4,1.3),(1.1,1.55),(1.16,1.68),(1.06,1.7),(.95,1.6),(0,1.55)],'#d9cfc0',n=32);H.lathe([(.2,1.55),(.15,2.0),(.25,2.1),(.5,2.2),(.53,2.28),(.45,2.28),(0,2.2)],'#d9cfc0',n=24)
    # fish on top
    H.ball((0,2.62,0),.26,'#57b6d9',(1,.9,1.5));H.prism([(0,0),(.28,.3),(.0,.2),(-.28,.3)],-.04,.04,'#57b6d9',(0,2.66,-.38),rot(-1.2,0,0));save(H.done())
    H=Hard('lamp');G=Hard('lamp_g');H.lathe([(.26,0),(.26,.14),(.13,.28),(.075,.5),(.065,2.5),(.11,2.6),(.06,2.66),(0,2.68)],'#2f4858',n=14)
    for s in(1,-1):H.ring((s*.2,2.55,0),.2,.03,'#2f4858',rot(1.5708,0,0),n=10,m=6,a0=0 if s>0 else 3.14,a1=3.14 if s>0 else 6.28)
    H.lathe([(.05,2.64),(.2,2.72),(.2,2.76)],'#2f4858',n=8);H.lathe([(.28,3.16),(.3,3.2),(.1,3.42),(0,3.5)],'#2f4858',n=8);G.lathe([(.17,2.76),(.25,3.17),(0,3.18)],'#ffffff',n=8);save(H.done());save(G.done(ao=False))
    H=Hard('fence')
    for x in(-.9,0,.9):H.prism([(-.09,0),(.09,0),(.09,.82),(0,.95),(-.09,.82)],-.045,.045,'#fff7ea',(x,0,0),var=.05)
    for x in(-.6,-.3,.3,.6):H.prism([(-.07,0),(.07,0),(.07,.66),(0,.78),(-.07,.66)],-.03,.03,'#fff7ea',(x,.05,0),var=.06)
    for y in(.28,.6):H.box((0,y,-.05),(2.05,.09,.05),'#f2e6d2',.015)
    save(H.done())
    H=Hard('bridge');n=17;Lh=9.6;f=lambda t:.95*math.sin(math.pi*t)
    for i in range(n):t=(i+.5)/n;x=(t-.5)*Lh;s=math.atan2(f(t+.01)-f(t-.01),.02*Lh);H.box((x,f(t)+.05,0),(Lh/n*.94,.12,2.7),'#c98d57',.025,rot(0,0,s),var=.22)
    for z in(1.3,-1.3):
        for i in range(7):t=.03+i*.94/6;x=(t-.5)*Lh;H.box((x,f(t)+.45,z),(.16,1.0,.16),'#9a623a',.03);H.ball((x,f(t)+1.0,z),.12,'#ffd28a',n=10)
        for i in range(12):t0=.03+i*.94/12;t1=.03+(i+1)*.94/12;a=V((t0-.5)*Lh,f(t0)+.82,z);b=V((t1-.5)*Lh,f(t1)+.82,z);m=(a+b)/2;H.box(tuple(m),(float(np.linalg.norm(b-a))+.03,.1,.09),'#b5763f',.02,rot(0,0,math.atan2(b[1]-a[1],b[0]-a[0])))
        for i in range(8):t0=i/8;t1=(i+1)/8;a=V((t0-.5)*Lh,f(t0)-.1,z*.85);b=V((t1-.5)*Lh,f(t1)-.1,z*.85);m=(a+b)/2;H.box(tuple(m),(float(np.linalg.norm(b-a))+.04,.26,.2),'#8a5632',.03,rot(0,0,math.atan2(b[1]-a[1],b[0]-a[0])))
    save(H.done(ground=False))
    H=Hard('pier')
    for i in range(34):H.box((0,.9,i*.5+.25),(3.0,.12,.46),'#c69260',.025,var=.24,R=rot(0,(random.random()-.5)*.02,0))
    for z in(.4,4.5,8.5,12.5,16.6):
        for x in(1.45,-1.45):H.cyl((x,.35,z),.17,2.6,'#8a5b38',n=10,var=.1);H.ring((x,1.3,z),.19,.05,'#efe0bd',n=12,m=6)
    for x in(1.1,-1.1):H.box((x,.75,8.5),(.2,.2,17),'#8a5b38',.03)
    save(H.done(ground=False))
    H=Hard('bench')
    for y,z,r in((.5,.12,0),(.5,-.08,0),(.72,-.24,-.25),(.92,-.29,-.25)):H.box((0,y,z),(1.7,.07,.17),'#d08f52',.02,rot(r*3.2 if r else 0,0,0) if 0 else rot(1.3 if r else 0,0,0),var=.1)
    for x in(.68,-.68):H.box((x,.25,.1),(.09,.5,.09),'#2f4858',.02);H.box((x,.5,-.2),(.09,1.0,.09),'#2f4858',.02,rot(-.15,0,0))
    save(H.done())
    H=Hard('crate');H.box((0,.4,0),(.72,.72,.72),'#c98d57',.02)
    for s in(1,-1):
        for t in(1,-1):H.box((s*.37,.4,t*.37),(.12,.82,.12),'#a06a3c',.02);H.box((0,.4+s*.36,t*.38),(.82,.11,.06),'#a06a3c',.02);H.box((t*.38,.4+s*.36,0),(.06,.11,.82),'#a06a3c',.02)
    for t in(1,-1):H.box((0,.4,t*.375),(.9,.1,.05),'#b57b47',.015,rot(0,0,.78))
    save(H.done())
    H=Hard('barrel');H.lathe([(0,0),(.3,0),(.38,.25),(.41,.48),(.38,.71),(.3,.96),(.26,.96),(.26,.9),(0,.9)],'#b9783f',n=18);[H.ring((0,y,0),r,.03,'#4a5560',n=18,m=6) for y,r in((.16,.35),(.36,.40),(.6,.40),(.8,.35))];save(H.done())
    for n,c in(('stall','#f2473c'),('stall2','#18a58f')):
        H=Hard(n)
        for x in(1.45,-1.45):
            for z,h in((.75,2.3),(-.75,2.75)):H.box((x,h/2,z),(.13,h,.13),'#a06a3c',.025)
        H.box((0,.55,.55),(2.9,.9,.5),'#d9a168',.04);H.box((0,1.03,.58),(3.1,.1,.75),'#b57b47',.03)
        for i in range(7):H.box((-1.26+i*.42,.55,.82),(.38,.8,.04),'#e5b57f',.015,var=.15)
        for i in range(8):x=-1.58+i*.45;cc=c if i%2 else '#fffaf0';H.box((x,2.62,0),(.45,.06,2.2),cc,.01,rot(.24,0,0));H.prism([(-.225,0),(.225,0)]+[(.225*math.cos(t),-.02+.2*math.sin(t)) for t in np.linspace(0,-math.pi,7)],0,.05,cc,(x,2.36,1.05),bev=0)
        R=random.Random(3)
        for i in range(4):
            x=-1.1+i*.74;H.box((x,1.16,.6),(.62,.18,.56),'#c98d57',.02)
            for k in range(9):H.ball((x-.2+.2*(k%3),1.28+.02*R.random(),.42+.18*(k//3)),.105,[['#ff4f4f','#ff9a2e','#ffe14a','#7ccf4a'],['#ffd1e0','#8fd8ff','#ffe9a8','#d8c2ff']][n=='stall2'][i],n=8,var=.15)
        save(H.done())
    H=Hard('sign');H.cyl((0,.95,0),.08,1.9,'#8a5b38',n=10)
    for y,s,ry in((1.62,1,.25),(1.25,-1,-.2)):H.prism([(-.62,-.15),(.45,-.15),(.68,0),(.45,.15),(-.62,.15)] if s>0 else [(.62,-.15),(-.45,-.15),(-.68,0),(-.45,.15),(.62,.15)],-.04,.04,'#e0a566',(0,y,.1),rot(0,ry,0),var=.1)
    H.ball((0,1.95,0),.12,'#ffd28a',n=10);save(H.done())
    H=Hard('flag');H.cyl((0,.95,0),.055,1.9,'#fffaf0',n=10);H.ball((0,1.95,0),.1,'#ffd23f',n=10);H.cyl((0,.08,0),.24,.16,'#b8afa4',n=14);H.box((0,1.4,.07),(.96,.9,.07),'#fffaf0',.05);save(H.done())
    H=Hard('mill')
    H.lathe([(0,0),(1.9,0),(1.9,.5),(1.7,.6),(1.2,4.6),(1.3,4.7),(1.3,4.8)],'#fff3dc',n=24);H.lathe([(1.9,0),(1.93,.3),(1.9,.55)],'#b8afa4',n=24);H.lathe([(1.42,4.75),(1.36,5.0),(.8,5.9),(0,6.3)],'#3f6fb5',n=24)
    pts=[(-.42,0),(.42,0)]+[(.42*math.cos(t),1.35+.42*math.sin(t)) for t in np.linspace(0,math.pi,8)];H.prism([(x*1.3,y*1.1) for x,y in pts],0,.2,'#e6d5b5',(0,.05,1.72));H.prism(pts,0,.3,'#d9573f',(0,.05,1.70));H.cyl((0,5.15,1.25),.14,1.0,'#8a5b38',rot(1.5708,0,0),n=10)
    H.cyl((0,3.3,1.42),.36,.2,'#fffaf0',rot(1.47,0,0),n=16);H.cyl((0,3.3,1.5),.27,.1,'#7fc6e6',rot(1.47,0,0),n=16);save(H.done())
    H=Hard('blades');H.ball((0,0,.05),.25,'#ffd23f')
    for k in range(4):
        R=rot(0,0,k*1.5708);q=lambda x,y,z:tuple(R@V(x,y,z));H.box(q(0,1.6,0),(.12,3.1,.09),'#8a5b38',.02,R)
        for i in range(6):H.box(q(.32,.75+i*.44,.02),(.62,.38,.03),'#ffffff' if (i+k)%2 else '#ff8f7a',.01,R)
    save(H.done(ground=False))
    H=Hard('cake');H.cyl((0,.05,0),.55,.08,'#bfe3f5',n=28);H.cyl((0,.28,0),.42,.4,'#fff0d8',n=28,b=.05);H.lathe([(.44,.36),(.45,.48),(.4,.54),(0,.54)],'#ff9dbd',n=28)
    for i in range(10):a=i*.628;H.ball((.43*math.sin(a),.34-.04*(i%3),.43*math.cos(a)),.075,'#ff9dbd',(1,1.3,.7),n=8)
    for i in range(6):a=i*1.047;H.ball((.3*math.sin(a),.60,.3*math.cos(a)),.085,'#ffffff',n=8);H.ball((.3*math.sin(a),.69,.3*math.cos(a)),.07,'#ff3d52',(1,1.1,1),n=8)
    H.cyl((0,.7,0),.035,.3,'#8fd8ff',n=8);H.ball((0,.92,0),.055,'#ffb020',(1,1.6,1),n=8);save(H.done())
    for n,c in(('drum1','#f2473c'),('drum2','#2f6fdb'),('drum3','#1f9d6b')):
        H=Hard(n);H.lathe([(.5,0),(.62,.2),(.64,.6),(.58,.8)],c,n=24);H.lathe([(.6,.78),(.62,.84),(0,.86)],'#fff6e0',n=24);H.ring((0,.78,0),.61,.05,'#ffd23f',n=24,m=6);H.ring((0,.06,0),.53,.05,'#ffd23f',n=24,m=6)
        for i in range(8):a=i*.785;H.box((.635*math.sin(a+.2),.42,.635*math.cos(a+.2)),(.04,.62,.03),'#fff6e0',0,rot(0,a+.2,.35))
        save(H.done())
    H=Hard('bell')
    for x in(.75,-.75):H.box((x,1.1,0),(.15,2.2,.15),'#8a5b38',.03)
    H.box((0,2.2,0),(1.9,.16,.2),'#8a5b38',.03);H.prism([(-1.15,0),(1.15,0),(0,.55)],-.45,.45,'#e2543f',(0,2.3,0));H.lathe([(.06,2.05),(.16,1.98),(.22,1.6),(.28,1.42),(.38,1.32),(.34,1.3),(0,1.5)],'#ffc93c',n=20);H.ball((0,1.3,0),.08,'#b57b1a',n=8);save(H.done())
    H=Hard('mailbox');H.box((0,.45,0),(.12,.9,.12),'#8a5b38',.02);H.box((0,1.0,0),(.5,.36,.34),'#f2473c',.1);H.box((0,1.03,.18),(.3,.04,.02),'#7a1e18',0);save(H.done())
    H=Hard('arch')
    for x in(2.0,-2.0):H.box((x,1.5,0),(.35,3.0,.35),'#a06a3c',.05);H.box((x,.2,0),(.6,.4,.6),'#b8afa4',.06)
    for i in range(12):a=.25+i*(math.pi-.5)/11;H.box((2.3*math.cos(a),2.7+1.05*math.sin(a),0),(.66,.28,.3),'#c98d57',.04,rot(0,0,a+1.57),var=.1)
    H.box((0,3.15,.1),(2.9,.72,.14),'#fff3dc',.06);H.box((0,3.15,.05),(3.1,.9,.1),'#8a5b38',.05);save(H.done())
    for n,c,k in(('fl1','#ff5d7e','#ffd23f'),('fl2','#ffd23f','#ff8a2e'),('fl3','#ffffff','#ffc21f'),('fl4','#a77bff','#ffe27a')):
        H=Hard(n);H.cyl((0,.2,0),.016,.4,'#4ea34e',n=5,b=.002);H.ball((.07,.14,0),.07,'#57b257',(1.3,.3,.6),n=6)
        for j in range(5):u=j*1.2566;H.ball((.085*math.cos(u),.42+.02,.085*math.sin(u)),.062,c,(1.1,.45,1.1),n=6)
        H.ball((0,.45,0),.05,k,n=6);save(H.done(dist=.4))
# ---------- nature ----------
def nature():
    rng=random.Random(5)
    def leafy(n,cs,trunk,lo,hi,tris,cols):
        M=Model(n)
        M.add(chain(trunk,[.24,.17,.13][:len(trunk)]),'#8a5d3b',k=.1)
        for i in range(4):a=i*1.57+.4;M.add(cap((0,.1,0),(.36*math.sin(a),.0,.36*math.cos(a)),.13,.05),'#8a5d3b',k=.12)
        for i,(x,y,z,r) in enumerate(cs):M.add(lambda p,c=V(x,y,z),r=r:np.sqrt(((p-c)**2*V(1,1.25,1)).sum(-1))-r-.055*np.sin(p[...,0]*9+y*3)*np.sin(p[...,1]*9)*np.sin(p[...,2]*9+x*3),cols[i%len(cols)],k=.10)
        M.paint(lambda p:-(p[...,1]-hi[1]*.62),'#b8e06a',.9,a=.45);q=soft(M,lo,hi,.045,420);q['name']=n+'_l';save(q);return soft(M,lo,hi,.045,tris)
    save(leafy('tree1',[(0,2.5,0,1.05),(.7,2.15,.3,.75),(-.7,2.2,.25,.8),(.1,2.1,-.7,.78),(.05,3.2,.05,.7),(-.1,2.0,.75,.68)],[(0,0,0),(.05,.8,0),(0,1.7,0)],(-1.7,-.1,-1.7),(1.7,4.1,1.7),1700,['#4fa84a','#5bb450','#47a04a']))
    save(leafy('tree2',[(0,2.3,0,.95),(.2,3.3,.1,.8),(0,4.1,0,.55),(-.45,2.7,.3,.6),(.5,2.5,-.3,.62)],[(0,0,0),(-.05,.8,0),(0,1.6,0)],(-1.5,-.1,-1.5),(1.5,4.9,1.5),1600,['#3d9a5a','#4aa862']))
    save(leafy('tree3',[(0,2.3,0,1.0),(.75,2.0,.2,.72),(-.7,2.0,.1,.75),(0,2.0,-.6,.75),(0,2.9,0,.7),(.1,1.9,.7,.66)],[(0,0,0),(.08,.7,0),(0,1.5,0)],(-1.7,-.1,-1.7),(1.7,3.8,1.7),1700,['#ff9fbd','#ffb0c8','#f58fb2']))
    M=Model('pine');M.add(cap((0,0,0),(0,1.2,0),.2,.16),'#7c5235')
    for i,(y,r) in enumerate(((1.1,1.15),(1.85,.95),(2.6,.74),(3.3,.5))):
        M.add(lambda p,y=y,r=r,i=i:np.maximum((np.sqrt(p[...,0]**2+p[...,2]**2)+(p[...,1]-y)*.95-r-.05*np.sin(np.arctan2(p[...,0],p[...,2])*9+i))*.72,y-.05*np.cos(np.arctan2(p[...,0],p[...,2])*9+i)-p[...,1])-.05,'#2f8a5c' if i%2 else '#37966a',k=.08)
    save(soft(M,(-1.45,-.1,-1.45),(1.45,4.6,1.45),.045,1700));q=soft(M,(-1.45,-.1,-1.45),(1.45,4.6,1.45),.045,420);q['name']='pine_l';save(q)
    M=Model('palm');M.add(chain([(0,0,0),(.12,1.0,0),(.34,2.0,0),(.66,3.0,0)],[.22,.17,.14,.13]),'#b98a58',k=.05);M.paint(lambda p:np.abs((p[...,1]*4)%1-.5)*.25-.03,'#93683e',.02)
    for i in range(7):
        a=i*.8976;d=V(math.sin(a),0,math.cos(a));c=V(.66,3.05,0);pts=[tuple(c+d*t+V(0,.42*math.sin(t*1.9)-.30*t*t,0)) for t in(0,.45,.9,1.35,1.75)];
        for j in range(4):
            A=V(*pts[j]);B=V(*pts[j+1]);mid=(A+B)/2;e=math.atan2(-(B-A)[1],np.linalg.norm((B-A)[[0,2]]));M.add(ell(tuple(mid),([.15,.24,.24,.15][j],.045,.33),rot(0,a,0)@rot(e,0,0)),'#4cae55' if i%2 else '#5dbb58',k=.05)
    for a in(0,2.1,4.2):M.add(ell((.66+.15*math.sin(a),2.93,.15*math.cos(a)),.12),'#8a5a34',k=.01)
    save(soft(M,(-1.4,-.1,-2.0),(2.6,3.9,2.0),.035,2400));q=soft(M,(-1.4,-.1,-2.0),(2.6,3.9,2.0),.035,700);q['name']='palm_l';save(q)
    M=Model('bush');[M.add(ell((x,y,z),(r,r*.85,r)),c,k=.08) for x,y,z,r,c in((0,.38,0,.5,'#55ad4e'),(.45,.3,.1,.38,'#4aa34b'),(-.45,.3,.05,.4,'#4aa34b'),(.1,.32,.4,.36,'#61b854'),(-.1,.3,-.38,.36,'#4aa34b'))]
    for i in range(16):a=i*2.4;h=.25+.4*(i%5)/5;r=.52-.3*(h-.25);M.add(ell((r*1.15*math.sin(a),h+.1,r*math.cos(a)),.055),['#ff6f8f','#ffe27a','#ffffff'][i%3],k=.005)
    save(soft(M,(-1,-.05,-.9),(1,1.0,.9),.03,1100))
    for n,s in(('rock1',1),('rock2',2),('rock3',3)):
        M=Model(n);r=np.random.RandomState(s);C=[(0,.25,0,.62)]+[(float(r.uniform(-.5,.5)),float(r.uniform(.05,.4)),float(r.uniform(-.5,.5)),float(r.uniform(.3,.5))) for _ in range(3)]
        for x,y,z,q in C:
            pl=r.normal(size=(9,3)).astype(np.float32);pl/=np.linalg.norm(pl,axis=1,keepdims=True);M.add(lambda p,c=V(x,y,z),q=q,pl=pl:np.maximum(np.max((p-c)@pl.T,-1),np.sqrt(((p-c)**2).sum(-1))*.86)-q*.86,'#9a9ba6',k=.05)
        M.paint(lambda p:.42-p[...,1]+.12*np.sin(p[...,0]*7)*np.cos(p[...,2]*6),'#7fb35c',.05,a=.85 if s!=3 else 0);save(soft(M,(-1.7,-.1,-1.7),(1.7,1.9,1.7),.045,700))
    M=Model('mush');M.add(cap((0,0,0),(0,.55,0),.30,.24),'#fff0d8');M.add(inter(ell((0,.55,0),(.92,.55,.92)),half(1,.5,-1),.06),'#f2473c',k=.02,id='c');M.add(inter(ell((0,.5,0),(.8,.1,.8)),half(1,.56),.02),'#ffe3c2',k=.01)
    for a,e in((0,.9),(1.2,.5),(2.4,.75),(3.6,.5),(4.8,.8),(5.6,.35),(.6,1.5)):M.paint(ell((.92*math.sin(a)*math.cos(e),.55+.55*math.sin(e),.92*math.cos(a)*math.cos(e)),.17),'#ffffff',.015,['c'])
    save(soft(M,(-1.05,-.05,-1.05),(1.05,1.25,1.05),.025,1800))
    for n,cs in(('cloud1',[(0,0,0,1.3),(1.3,-.2,.1,.95),(-1.35,-.15,0,1.0),(.5,.6,0,.9),(-.6,.45,.1,.85),(2.1,-.4,0,.6),(-2.2,-.4,0,.62)]),('cloud2',[(0,0,0,1.0),(1.0,-.15,0,.75),(-1.0,-.2,.1,.7),(.2,.5,0,.7)])):
        M=Model(n);[M.add(ell((x,y,z),(r,r*.85,r*.9)),'#ffffff',k=.3) for x,y,z,r in cs];M.paint(lambda p:p[...,1]+.35,'#c9dcf5',.5,a=.8);save(soft(M,(-3.1,-1.3,-1.5),(3.1,1.8,1.5),.09,1300,ao=.3,fur=0))
    M=Model('shell');f=lambda p:np.arctan2(p[...,0],p[...,1]+.18)
    M.add(lambda p:ell((0,.17,0),(.21,.19,.075))(p)-.013*np.cos(f(p)*17),'#ffb3c9',k=.01);M.paint(lambda p:np.cos(f(p)*17)*.02,'#ff86a9',.01);M.add(union(ell((.05,.0,0),(.06,.035,.045)),ell((-.05,.0,0),(.06,.035,.045)),k=.01),'#ffe0ea',k=.02);M.paint(ell((0,.37,0),(.25,.07,.2)),'#fff3f7',.03)
    save(soft(M,(-.27,-.06,-.14),(.27,.42,.14),.008,700,ao=.6,fur=.1))
    def star(p):
        k1=(.809017,-.587785);x=np.abs(p[...,0]);y=p[...,1].copy();R=.72;rf=.52
        for kx in(1,-1):
            m=2*np.maximum(k1[0]*kx*x+k1[1]*y,0);x=x-m*k1[0]*kx;y=y-m*k1[1]
        x=np.abs(x);y=y-R;bx=-rf*k1[1];by=rf*k1[0]-1;h=np.clip((x*bx+y*by)/(bx*bx+by*by),0,R);d=np.sqrt((x-bx*h)**2+(y-by*h)**2)*np.sign(y*bx-x*by)
        return d*.72+np.sqrt(p[...,2]**2+.0016)*.69
    M=Model('star');M.add(lambda p:star(p)-.10,'#ffe066',fur=0);save(soft(M,(-.9,-.9,-.45),(.9,.95,.45),.022,1400,ao=.15,fur=0))
    for k,(sx,sy) in enumerate(((1,1),(-1,1),(1,-1),(-1,-1))):
        M=Model('shard%d'%(k+1));M.add(inter(lambda p:star(p)-.10,lambda p,sx=sx,sy=sy:np.maximum(-(p[...,0]*sx)+.012+.05*np.sin(p[...,1]*9)*sx,-((p[...,1]-.05)*sy)+.012+.04*np.sin(p[...,0]*11)*sy),.015),'#ffe066',fur=0);save(soft(M,(-.9,-.9,-.45),(.9,.95,.45),.022,600,ao=.15,fur=0))
    M=Model('boat');hull=ell((0,.62,0),(.85,.72,2.05));inn=ell((0,.78,0),(.72,.66,1.86))
    M.add(cut(inter(hull,lambda p:p[...,1]-.62-.10*(p[...,2]/1.6)**2,.02),inn,.02),'#2f7fc4',id='h');M.paint(lambda p:.48-p[...,1],'#fffaf0',.01,['h']);M.paint(lambda p:np.abs(p[...,1]-.50)-.03,'#f2473c',.01,['h'])
    for z in(-.75,.15,.95):M.add(box((0,.47,z),(.64-.1*abs(z),.035,.16),.02),'#c98d57',k=.01)
    M.add(box((0,.24,0),(.5,.03,1.3),.02),'#b57b47',k=.01);save(soft(M,(-1,-.15,-2.2),(1,.95,2.2),.03,2600,fur=.2))
    M=Model('cave')
    for x,y,z,a,b,c,co in((0,1.5,-2.6,3.6,3.0,2.9,'#8f8aa5'),(-3.1,.9,-1.8,1.9,1.9,1.9,'#7f7b98'),(3.2,.9,-2.0,2.0,2.0,2.0,'#7f7b98'),(-2.1,.4,.2,1.0,1.0,.9,'#8f8aa5'),(2.2,.3,.3,.95,.9,.9,'#8f8aa5'),(1.2,3.2,-2.4,1.5,1.3,1.4,'#9893ad'),(-1.4,3.0,-2.8,1.4,1.2,1.3,'#9893ad')):
        M.add(lambda p,f=ell((x,y,z),(a,b,c)):f(p)+.13*np.sin(p[...,0]*2.3+p[...,1])*np.sin(p[...,1]*2.9)*np.sin(p[...,2]*2.5),co,k=.35)
    M.parts=[dict(f=(lambda P0:lambda p:-smin(-min_all(P0,p),union(cap((0,1.0,1.5),(0,1.0,-2.2),1.5,1.35),k=0)(p),.18))(list(M.parts)),c=hexc('#8f8aa5'),b='body',k=0,fur=.5,id=None)]
    M.paint(lambda p:2.9-p[...,1]+.5*np.sin(p[...,0]*1.7)*np.cos(p[...,2]*1.9),'#79b45a',.15,a=.95);M.paint(union(cap((0,1.0,1.0),(0,1.0,-2.3),1.42,1.3),k=0),'#3b3558',.5,a=.8);M.paint(lambda p:np.abs((p[...,1]*1.3+.2*np.sin(p[...,0]))%1-.5)*.7-.05,'#756f8f',.05,a=.5)
    save(soft(M,(-5.4,-.3,-5.8),(5.5,4.9,1.5),.085,4200))
    M=Model('fish');M.add(ell((0,.16,0),(.17,.15,.32)),'#ff9a2e');M.add(union(ell((0,.24,-.40),(.03,.13,.08),rot(.5,0,0)),ell((0,.10,-.40),(.03,.11,.08),rot(-.5,0,0)),k=.02),'#ff7a1e',k=.03);M.both(lambda S:ell((.145*S,.2,.17),(.03,.045,.045)),'#ffffff','body',.004);M.both(lambda S:ell((.168*S,.2,.18),(.015,.026,.026)),'#1c1c2a','body',.002);M.paint(lambda p:np.abs((p[...,2]/.13)%1-.5)*.13-.02,'#ffe0b0',.01,a=.8);save(soft(M,(-.24,-.02,-.56),(.24,.38,.36),.013,700,fur=.1))
    M=Model('ball');M.add(ell((0,.5,0),.5),'#ffffff');M.paint(lambda p:-np.sin(np.arctan2(p[...,0],p[...,2])*3)*.3,'#f2473c',.02);M.paint(lambda p:np.maximum(-np.sin(np.arctan2(p[...,0],p[...,2])*3)*.3,-np.cos(np.arctan2(p[...,0],p[...,2])*1.5+.5)*.3),'#2f7fe0',.02);M.paint(lambda p:np.sqrt(p[...,0]**2+p[...,2]**2)-.12,'#ffd23f',.01);save(soft(M,(-.55,-.05,-.55),(.55,1.05,.55),.018,2200,ao=.3,fur=0))
    M=Model('mound');M.add(inter(ell((0,0,0),(.95,.55,.95)),half(1,-.05),.02),'#9a6a42');[M.add(ell((.6*math.sin(a),.22+.1*(i%3),.6*math.cos(a)),.2),'#8a5c38',k=.06) for i,a in enumerate(np.arange(8)*.785)];M.add(ell((0,.45,0),(.4,.16,.4)),'#5b3a24',k=.05);save(soft(M,(-1.1,-.1,-1.1),(1.1,.8,1.1),.035,800))
# ---------- leafy trees: a soft core plus hundreds of leaf cards ----------
TILE=lambda t:np.array([(t%4)/4,(t//4)/2],np.float32)
class Cards:
    def __init__(s,core=None):
        s.P=[];s.N=[];s.C=[];s.U=[];s.I=[];s.n=0
        if core is not None:
            k=len(core['p']);s.P.append(core['p']);s.N.append(core['n']);s.C.append(core['c']);s.U.append(np.tile(TILE(7)+V(.125,.25),(k,1)).astype(np.float32));s.I.append(core['i']);s.n=k
    def quad(s,c,ux,uy,n,col,t,flip=False,bend=0,ns=None):
        m=.006;o=TILE(t);a=[(-.5,0),(.5,0),(.5,1),(-.5,1)];p=[c+ux*x+uy*y for x,y in a];uv=[(o[0]+m+((1-x-.5) if flip else (x+.5))*(.25-2*m),o[1]+m+(1-y)*(.5-2*m)) for x,y in a]
        s.P.append(np.array(p,np.float32));s.N.append(np.array(ns if ns is not None else [n]*4,np.float32));s.C.append(np.tile(col,(4,1)).astype(np.float32));s.U.append(np.array(uv,np.float32));s.I.append(np.array([(0,1,2),(0,2,3)],np.int32)+s.n);s.n+=4
    def out(s,name):
        P=np.concatenate(s.P);print(name,len(P),'v',sum(len(i) for i in s.I),'t',flush=True);return dict(name=name,p=P,n=np.concatenate(s.N),c=np.clip(np.concatenate(s.C),0,1),uv=np.concatenate(s.U),i=np.concatenate(s.I))
def unit(v):return v/(np.linalg.norm(v)+1e-9)
def canopy(name,blobs,trunk,cols,tile,cards,size,core_tris,dark,lo=False,branches=()):
    rg=np.random.RandomState(len(name)*7+3)
    M=Model(name);rad=[.25,.18,.14,.12][:len(trunk)]
    M.add(lambda p,f=chain(trunk,rad):f(p)+.012*np.sin(np.arctan2(p[...,0],p[...,2])*7+p[...,1]*3),'#8d6444',k=.1)
    for i in range(5):a=i*1.257+.4;M.add(cap((0,.16,0),(.40*math.sin(a),-.03,.40*math.cos(a)),.11,.045),'#84593b',k=.14)
    for a,b,r in branches:M.add(cap(a,b,r,r*.6),'#8d6444',k=.08)
    F=Model('f')
    for x,y,z,r in blobs:F.add(ell((x,y,z),(r,r*.86,r)),dark,k=.16);M.add(ell((x,y,z),(r*.80,r*.68,r*.80)),dark,k=.16)
    M.paint(lambda p:np.abs(((np.arctan2(p[...,0],p[...,2])*3.5+np.sin(p[...,1]*5)*.5)%1)-.5)*.12-.014,'#6b4730',.02,None,.5) if 0 else None
    B=np.array(blobs);ext=B[:,3].max()+.3;lo_=(B[:,0].min()-ext,-.12,B[:,2].min()-ext);hi_=(B[:,0].max()+ext,B[:,1].max()+ext,B[:,2].max()+ext)
    core=soft(M,lo_,hi_,.05,core_tris if not lo else core_tris//2,ao=.8,fur=.4);K=Cards(core);n=cards if not lo else cards//4;sz=size if not lo else size*1.75
    top=(B[:,1]+B[:,3]).max();bot=(B[:,1]-B[:,3]).min();w=B[:,3]**2;w=w/w.sum()
    def g(p,e=.02):return unit(np.array([F.d((p+np.eye(3,dtype=np.float32)[i]*e)[None])[0]-F.d((p-np.eye(3,dtype=np.float32)[i]*e)[None])[0] for i in range(3)]))
    k=0
    while k<n:
        b=blobs[rg.choice(len(blobs),p=w)];d=unit(rg.normal(size=3)).astype(np.float32);p=V(*b[:3])+d*b[3]*V(1,.86,1)
        v=F.d(p[None])[0]
        if v<-.10:continue
        nn=g(p);depth=rg.rand();p=p+nn*(-.10+.20*depth);h=(p[1]-bot)/(top-bot)
        fn=unit(nn*.75+rg.normal(size=3)*.55);t=unit(np.cross(fn,rg.normal(size=3)));bi=np.cross(fn,t);q=sz*(.75+.5*rg.rand())
        c=hexc(cols[rg.randint(len(cols))])*(.62+.30*depth+.28*h)*(1+.16*(rg.rand()-.5));c=c*(1-.18*max(0,-nn[1]))
        sn=unit(nn+V(0,.35,0));K.quad(p-bi*q*.5,t*q,bi*q,sn,c,tile,rg.rand()<.5);k+=1
    return K.out(name+('_l' if lo else ''))
def trees():
    G=['#5fae45','#74c04e','#8fd05a','#55a244'];G2=['#4a9e57','#5db465','#78c56a'];PK=['#ffb3cd','#ffc9dc','#ff9cbf','#ffe0ea']
    for lo in(False,True):
        save(canopy('tree1',[(0,2.55,0,.98),(.72,2.2,.3,.70),(-.72,2.25,.25,.74),(.1,2.15,-.72,.72),(.05,3.2,.05,.66),(-.1,2.05,.76,.64)],[(0,0,0),(.05,.8,0),(0,1.5,0),(0,2.2,0)],G,0,620,.50,620,'#3c7f37',lo,[((0,1.3,0),(.5,1.9,.2),.09),((0,1.2,0),(-.5,1.9,.15),.09)]))
        save(canopy('tree2',[(0,2.2,0,.84),(.2,3.1,.1,.74),(0,3.9,0,.52),(-.42,2.65,.3,.56),(.46,2.45,-.3,.58)],[(0,0,0),(-.05,.8,0),(0,1.5,0),(.05,2.4,0)],G2,0,560,.46,560,'#2f7544',lo))
        save(canopy('tree3',[(0,2.35,0,.92),(.76,2.05,.2,.68),(-.72,2.05,.1,.70),(0,2.05,-.66,.70),(0,2.95,0,.64),(.1,1.95,.72,.62)],[(0,0,0),(.08,.7,0),(0,1.4,0),(0,2.0,0)],PK,1,640,.48,600,'#d9799c',lo,[((0,1.1,0),(.55,1.75,.1),.08),((.02,1.1,0),(-.5,1.75,.05),.08)]))
        b=canopy('bush',[(0,.36,0,.46),(.43,.28,.1,.35),(-.43,.28,.05,.37),(.1,.30,.38,.33),(-.1,.28,-.36,.33)],[(0,0,0),(0,.2,0)],['#63b04a','#7cc457','#55a244'],0,230,.34,260,'#3c7f37',lo);
        if not lo:
            K=Cards(b and dict(p=b['p'],n=b['n'],c=b['c'],i=b['i']));K.U=[b['uv']];rg=np.random.RandomState(4)
            for i in range(22):
                d=unit(rg.normal(size=3)*V(1,.6,1)+V(0,.55,0));p=V(0,.28,0)+d*V(.74,.52,.62);fn=unit(d+rg.normal(size=3)*.25);t=unit(np.cross(fn,V(.3,1,.2)));bi=np.cross(fn,t);K.quad(p-bi*.10,t*.20,bi*.20,unit(d+V(0,.4,0)),hexc(['#ff7fa6','#fff2b0','#ffffff','#ffb0cf'][i%4]),4)
            b=K.out('bush')
        save(b)
        # pine: rings of needle sprays round a dark core
        rg=np.random.RandomState(9);M=Model('pine');M.add(cap((0,0,0),(0,1.3,0),.19,.14),'#7c5840')
        for i in range(4):a=i*1.571+.3;M.add(cap((0,.1,0),(.3*math.sin(a),-.03,.3*math.cos(a)),.08,.04),'#7c5840',k=.1)
        M.add(lambda p:(np.maximum(np.sqrt(p[...,0]**2+p[...,2]**2)-np.clip((4.45-p[...,1])*.235,0,1),.95-p[...,1]))*.9,'#1f5f43',k=.05);core=soft(M,(-1.2,-.1,-1.2),(1.2,4.7,1.2),.05,420 if not lo else 220,ao=.5,fur=.3);K=Cards(core);L=13 if not lo else 6
        for l in range(L):
            y=.95+(4.35-.95)*(l/(L-1))**.94;r=.34+(4.5-y)*.315;m=max(5,int((17 if not lo else 9)*(.35+.65*(1-l/(L-1)))))
            for j in range(m):
                a=(j+.5*(l%2)+rg.rand()*.35)/m*6.283;d=V(math.sin(a),0,math.cos(a));dr=-.42-.12*rg.rand();out=unit(d+V(0,dr,0));side=unit(np.cross(out,V(0,1,0)));st=V(0,y+.10,0)+d*r*.18;ln=r*(.92+.2*rg.rand());wd=.62*(.7+.5*r)*(1.6 if lo else 1)
                c=hexc(['#3f9a6b','#4cab74','#358a60'][rg.randint(3)])*(.78+.34*l/L+.12*(rg.rand()-.5));up_=unit(V(0,1,0)+d*.75);K.quad(st,side*wd,out*ln,up_,c,2,rg.rand()<.5)
        for j in range(3):a=j*1.05;K.quad(V(0,4.05,0),V(math.cos(a),0,math.sin(a))*.5,V(0,.62,0),V(0,1,0),hexc('#55b37c'),2)
        save(K.out('pine'+('_l' if lo else '')))
        # palm
        M=Model('palm');M.add(chain([(0,0,0),(.12,1.0,0),(.34,2.0,0),(.66,3.0,0)],[.23,.17,.145,.13]),'#b58c62',k=.05);M.paint(lambda p:np.abs((p[...,1]*4.5)%1-.5)*.22-.03,'#8a6541',.02)
        for a in(0,2.1,4.2):M.add(ell((.66+.16*math.sin(a),2.90,.16*math.cos(a)),.125),'#7d5330',k=.01)
        core=soft(M,(-.5,-.1,-.5),(1.1,3.3,.5),.04,620 if not lo else 260,ao=.6);K=Cards(core);rg=np.random.RandomState(2);nf=13 if not lo else 8;sg=6 if not lo else 3
        for i in range(nf):
            a=i*6.283/nf+rg.rand()*.3;d=V(math.sin(a),0,math.cos(a));lift=.55+.5*(i%3)/2;Ln=1.9+.3*rg.rand();f=lambda t:V(.66,3.02,0)+d*Ln*t*(1-.12*t)+V(0,lift*t-1.55*t*t,0);side=unit(np.cross(V(0,1,0),d));col=hexc(['#5fbb55','#73c95c','#4fab50'][i%3])
            for j in range(sg):
                t0,t1=j/sg,(j+1)/sg;A,B_=f(t0),f(t1);o=TILE(3);m_=.006;u0,u1=o[0]+m_,o[0]+.25-m_;v0,v1=o[1]+m_+(1-t0)*(.5-2*m_),o[1]+m_+(1-t1)*(.5-2*m_);W=.86;dn=V(0,-.16,0);nn=unit(np.cross(side,unit(B_-A)));nn=nn if nn[1]>0 else -nn
                for s_ in(1,-1):
                    P4=[A,A+side*s_*W*.5+dn,B_+side*s_*W*.5+dn,B_];um=(u0+u1)/2;ue=u1 if s_>0 else u0;K.P.append(np.array(P4,np.float32));K.N.append(np.tile(unit(nn+side*s_*.25),(4,1)).astype(np.float32));K.C.append(np.tile(col*(.82+.3*t0),(4,1)).astype(np.float32));K.U.append(np.array([(um,v0),(ue,v0),(ue,v1),(um,v1)],np.float32));K.I.append(np.array([(0,1,2),(0,2,3)],np.int32)+K.n);K.n+=4
        save(K.out('palm'+('_l' if lo else '')))
def office():
    # 탐정 사무소 안: 가로 10, 세로 8, 높이 3.8. 앞쪽은 카메라가 보는 쪽이라 비워 둔다
    H=Hard('room');random.seed(7)
    for i in range(20):
        x=-5+.25+i*.5;o=random.random()*2
        for z0,z1 in((-4,-4+1.4+o),(-4+1.4+o,min(4.,2.2+o)),(min(4.,2.2+o),4)):
            if z1-z0>.1:H.box((x,-.05,(z0+z1)/2),(.485,.1,z1-z0-.015),random.choice(['#b9814f','#c48c58','#ad7645','#c08550']),.012,var=.07)
    W='#f6e6c8';D='#8a5b3c'
    # 뒷벽(가운데 둥근 창)
    H.box((-3.4,1.9,-4.1),(3.2,3.8,.2),W,.02);H.box((3.4,1.9,-4.1),(3.2,3.8,.2),W,.02);H.box((0,.55,-4.1),(3.6,1.1,.2),W,.02);H.box((0,3.5,-4.1),(3.6,.6,.2),W,.02)
    for i in range(24):
        a0,a1=i*.2618,(i+1)*.2618;r=1.05;p=[(r*math.sin(a0),2.15+r*math.cos(a0)),(r*math.sin(a1),2.15+r*math.cos(a1))]
        am=(a0+a1)/2;sx=1.82 if math.sin(am)>0 else -1.82;sy=3.22 if math.cos(am)>0 else 1.08
        q=lambda a:(max(-1.82,min(1.82,2.6*math.sin(a))),max(1.08,min(3.22,2.15+2.6*math.cos(a))))
        H.prism([p[0],p[1],q(a1),q(a0)],-4.2,-4.0,W,bev=0)
    H.ring((0,2.15,-4.0),1.07,.09,D,rot(1.5708,0,0),n=36,m=8);H.box((0,2.15,-4.03),(.06,2.1,.06),D,.01);H.box((0,2.15,-4.03),(2.1,.06,.06),D,.01)
    H.box((-5.1,1.9,0),(.2,3.8,8.2),W,.02);H.box((5.1,1.9,0),(.2,3.8,8.2),W,.02)
    for z in(-3.95,):H.box((0,.45,z),(10,.9,.07),'#7fa9b8',.01)
    for i in range(21):H.box((-5+i*.5,.45,-3.9),(.05,.86,.03),'#6b95a6',.008)
    H.box((0,.93,-3.9),(10,.09,.12),D,.02);H.box((0,.07,-3.9),(10,.16,.1),D,.02)
    for sx in(-1,1):
        H.box((sx*4.97,.45,0),(.07,.9,8),'#7fa9b8',.01);H.box((sx*4.92,.93,0),(.12,.09,8),D,.02);H.box((sx*4.93,.07,0),(.1,.16,8),D,.02)
        for i in range(16):H.box((sx*4.92,.45,-3.75+i*.5),(.03,.86,.05),'#6b95a6',.008)
    for x in(-5,-1.9,1.9,5):H.box((x,1.9,-3.96),(.2,3.8,.16),D,.03)
    H.box((0,3.74,-3.9),(10.3,.22,.28),D,.03);H.box((-5,3.74,0),(.28,.22,8.3),D,.03);H.box((5,3.74,0),(.28,.22,8.3),D,.03)
    for z in(-2.2,.4):H.box((0,3.78,z),(10,.16,.18),D,.03)
    save(H.done(ground=False))
    # 침대 셋
    H=Hard('bedb');H.box((0,.25,0),(1.25,.3,2.2),'#a9713f',.05);H.box((0,.62,-1.08),(1.35,.95,.12),'#8a5b3c',.06);H.box((0,.42,1.08),(1.35,.55,.1),'#8a5b3c',.05);H.box((0,.48,.02),(1.14,.22,2.0),'#fffaf0',.08);H.box((0,.56,.38),(1.2,.18,1.35),'#ffc93c',.08);H.box((0,.64,-.68),(.8,.18,.42),'#ffffff',.08)
    for i in range(4):H.ball((-.36+i*.24,.66,.3+(i%2)*.4),.06,'#fff3b0',(1,.3,1),n=8)
    save(H.done())
    H=Hard('bedh');H.cyl((0,.22,0),.78,.44,'#8a5b3c',n=22,r2=.9,b=.05)
    for i in range(26):
        a=i*.2417;H.cyl((.80*math.sin(a),.44+.03*(i%3),.80*math.cos(a)),.055,.7,random.choice(['#b98a58','#a5753f','#caa06a']),rot(1.5708,a+1.3+.25*(i%2),0),n=7,b=.01)
    H.cyl((0,.47,0),.70,.16,'#b58cff',n=24,b=.06);H.cyl((0,.57,.1),.42,.1,'#cdb3ff',n=20,b=.04);save(H.done())
    H=Hard('bedk');H.cyl((0,.20,0),.95,.4,'#3ecfb2',n=28,r2=1.05,b=.08);H.cyl((0,.40,0),.86,.14,'#dffaf3',n=28,b=.06)
    for i in range(12):a=i*.5236;H.ball((.98*math.sin(a),.40,.98*math.cos(a)),.17,'#8fe6d4',(1,.75,1),n=10)
    H.ball((0,.52,-.45),.3,'#ff8a5a',(1.2,.5,.8),n=14);save(H.done())
    # 책상과 수첩, 돋보기
    H=Hard('desk');H.box((0,.98,0),(2.3,.11,1.05),'#a9713f',.03)
    for sx in(-1,1):H.box((sx*.86,.48,0),(.5,.92,.9),'#8a5b3c',.03)
    for y in(.28,.62):
        for sx in(-1,1):H.box((sx*.86,y,.47),(.4,.26,.04),'#b9814f',.02);H.ball((sx*.86,y,.51),.035,'#ffd23f',n=8)
    H.box((-.35,1.07,.1),(.56,.07,.72),'#e2543f',.02,rot(0,.2,0));H.box((-.35,1.11,.1),(.5,.03,.66),'#fff6e0',.01,rot(0,.2,0))
    H.ring((.45,1.08,.18),.2,.035,'#ffd23f',rot(0,0,0),n=24,m=8);H.cyl((.45,1.07,.18),.18,.02,'#d6f1fa',n=20,b=.005);H.cyl((.62,1.07,.42),.04,.34,'#8a5b3c',rot(1.5708,.62,0),n=10)
    H.cyl((.88,1.08,-.28),.14,.06,'#2f4858',n=14);H.cyl((.88,1.3,-.28),.025,.44,'#2f4858',n=8);H.lathe([(.07,1.64),(.2,1.46),(.18,1.45),(.05,1.6)],'#3ecf8e',(.88,0,-.28),n=16);save(H.done())
    # 전시 선반
    H=Hard('shelf')
    for x in(-1.25,1.25):H.box((x,1.1,0),(.1,2.2,.5),'#8a5b3c',.02)
    for y in(.12,.82,1.52,2.18):H.box((0,y,0),(2.6,.09,.52),'#a9713f',.02)
    H.box((0,1.1,-.24),(2.5,2.2,.04),'#c99a6a',.01)
    cs=['#e2543f','#2f6fdb','#1f9d6b','#ffc93c','#8a4fd0','#ff8f7a'];x=-1.12
    while x<1.05:w=.07+random.random()*.06;h=.38+random.random()*.16;H.box((x+w/2,.17+h/2,-.02),(w,h,.34),random.choice(cs),.012);x+=w+.012
    save(H.done())
    H=Hard('rack');H.cyl((0,.05,0),.34,.1,'#8a5b3c',n=18);H.cyl((0,.95,0),.05,1.8,'#a9713f',n=12);H.ball((0,1.9,0),.09,'#ffd23f',n=12)
    for i in range(5):a=i*1.2566;H.cyl((.2*math.sin(a),1.62-.14*(i%2),.2*math.cos(a)),.028,.42,'#a9713f',rot(1.0,a,0),n=8);H.ball((.37*math.sin(a),1.74-.14*(i%2),.37*math.cos(a)),.05,'#ffd23f',n=8)
    save(H.done())
    H=Hard('scope')
    for i in range(3):a=i*2.094;H.cyl((.3*math.sin(a),.55,.3*math.cos(a)),.03,1.2,'#8a5b3c',rot(-.5*math.cos(a),0,.5*math.sin(a)),n=8)
    R=rot(-1.1,0,0);H.cyl((0,1.25,0),.14,.9,'#e2543f',R,n=18,b=.02);H.cyl(tuple(V(0,1.25,0)+R@V(0,.5,0)),.18,.16,'#ffd23f',R,n=18,b=.02);H.cyl(tuple(V(0,1.25,0)-R@V(0,.55,0)),.09,.3,'#2f4858',R,n=14,b=.02);save(H.done())
    H=Hard('sofa');H.box((0,.3,0),(2.2,.4,.95),'#e2705a',.1);H.box((0,.75,-.38),(2.2,.8,.28),'#e2705a',.12)
    for sx in(-1,1):H.box((sx*1.05,.52,0),(.28,.62,.98),'#d45f4a',.12);H.box((sx*.48,.54,.06),(.9,.16,.76),'#f08a72',.07)
    save(H.done())
    H=Hard('tea');H.cyl((0,.48,0),.72,.08,'#b9814f',n=30,b=.02);H.cyl((0,.24,0),.12,.44,'#8a5b3c',n=14);H.cyl((0,.04,0),.4,.08,'#8a5b3c',n=20)
    for a in(.4,2.5,4.6):H.lathe([(.05,.52),(.1,.54),(.13,.66),(.11,.66),(.09,.56),(0,.56)],'#ffffff',(.45*math.sin(a),0,.45*math.cos(a)),n=14)
    save(H.done())
    # 보물 상자
    H=Hard('chest');H.box((0,.3,0),(1.1,.58,.74),'#a9713f',.03)
    for x in(-.42,.42):H.box((x,.3,0),(.1,.62,.78),'#ffd23f',.02)
    H.box((0,.56,.38),(.2,.2,.05),'#ffd23f',.02);H.box((0,.55,0),(.96,.06,.6),'#3a2214',.01)
    for i in range(16):H.ball((-.36+.24*(i%4),.62+.04*((i*7)%3),-.18+.12*(i//4)),.085,random.choice(['#ffd23f','#ffc21f','#ff8fb4','#8fdcff']),(1,.55,1),n=8)
    save(H.done())
    H=Hard('lid');H.lathe([(.37,-.55),(.37,.55)],'#a9713f',(0,0,.0),rot(0,0,1.5708),n=16,a0=-1.5708,a1=1.5708)
    for x in(-.5,-.42,.42,.5):H.lathe([(.39,-.05),(.39,.05)],'#ffd23f',(x,0,0),rot(0,0,1.5708),n=16,a0=-1.5708,a1=1.5708)
    save(H.done(ground=False,ao=False))
    # 갈매기
    M=Model('gull');M.add(ell((0,.0,0),(.17,.16,.34)),'#ffffff');M.add(ell((0,.15,.27),(.125,.125,.13)),'#ffffff',k=.08);M.add(cap((0,.13,.39),(0,.10,.53),.035,.014),'#ffb020',k=.01);M.add(ell((0,.02,-.36),(.11,.04,.14)),'#8fa3b5',k=.05)
    M.both(lambda S:ell((.075*S,.19,.36),(.02,.026,.02)),'#22303a','body',.003);save(soft(M,(-.3,-.3,-.6),(.3,.4,.6),.016,900,ao=.15,fur=0))
    M=Model('wing');M.add(ell((.34,0,0),(.38,.03,.13)),'#f4f8fb');M.add(ell((.66,0,-.03),(.14,.022,.08)),'#5a6b7a',k=.04);save(soft(M,(-.1,-.1,-.25),(.85,.1,.25),.014,400,ao=0,fur=0))
def cards():
    M=Model('bug');M.add(ell((0,.5,0),(.5,.42,.55)),'#f2473c',id='b');M.add(ell((0,.45,.42),(.28,.27,.24)),'#26222f',k=.01);M.paint(lambda p:np.abs(p[...,0])-.022,'#26222f',.01,['b'])
    for x,y,z in((.25,.8,.1),(-.25,.8,.1),(.3,.65,-.25),(-.3,.65,-.25),(.42,.55,.15),(-.42,.55,.15)):M.paint(ell((x,y,z),.1),'#26222f',.01,['b'])
    M.both(lambda S:ell((.12*S,.55,.60),(.075,.09,.05)),'#ffffff','body',.003);M.both(lambda S:ell((.115*S,.55,.645),(.035,.045,.02)),'#26222f','body',.002);M.both(lambda S:union(cap((.1*S,.68,.5),(.2*S,.92,.6),.02),ell((.2*S,.93,.6),.045),k=.01),'#26222f','body',.01)
    save(soft(M,(-.6,-.05,-.65),(.6,1.05,.75),.018,1500,ao=.5,fur=.1))
    M=Model('drop');M.add(union(ell((0,.5,0),.42),cap((0,.62,0),(0,1.2,0),.30,.02),k=.25),'#35a7f0');M.paint(ell((-.16,.6,.36),(.07,.13,.1)),'#ffffff',.02);M.paint(ell((0,.2,0),(.5,.25,.5)),'#1c7fd6',.2,a=.7);save(soft(M,(-.5,0,-.5),(.5,1.3,.5),.018,1200,ao=.1,fur=0))
    M=Model('sunny');M.add(ell((0,.7,0),(.45,.45,.3)),'#ffcf33')
    for i in range(10):a=i*.6283;M.add(cap((.50*math.sin(a),.7+.50*math.cos(a),0),(.70*math.sin(a),.7+.70*math.cos(a),0),.075,.03),'#ff9a2e',k=.01)
    M.both(lambda S:ell((.15*S,.76,.27),(.045,.06,.03)),'#3a2a1a','body',.003);M.both(lambda S:ell((.27*S,.62,.23),(.06,.04,.03)),'#ff8a5a','body',.003);M.add(chain([(-.1,.62,.275),(0,.575,.285),(.1,.62,.275)],[.018,.02,.018]),'#3a2a1a',k=.003);save(soft(M,(-.85,-.15,-.4),(.85,1.55,.4),.018,1700,ao=.1,fur=0))
    M=Model('note');M.add(box((0,.0,0),(.30,.38,.055),.03),'#e2543f');M.add(box((.03,0,0),(.29,.355,.040),.01),'#fff6e0',k=.002);M.add(box((0,0,.05),(.16,.10,.012),.01),'#ffe27a',k=.002);M.add(box((.19,0,0),(.022,.39,.065),.01),'#2f4858',k=.003);save(soft(M,(-.4,-.45,-.12),(.4,.45,.12),.012,500,ao=.2,fur=0))
    M=Model('log');M.add(cap((-1.9,.34,0),(1.9,.30,.1),.34,.30),'#8a5d3b');M.add(cap((.6,.5,.1),(.8,.95,.25),.12,.09),'#8a5d3b',k=.1);P0=list(M.parts);M.parts=[dict(f=inter(lambda p:min_all(P0,p),lambda p:np.abs(p[...,0])-1.9,.02),c=hexc('#8a5d3b'),b='body',k=0,fur=.5,id=None)];M.paint(lambda p:1.84-np.abs(p[...,0]),'#e0b27c',.02);M.paint(ell((-.6,.72,0),(.8,.14,.4)),'#7fb35c',.05)
    save(soft(M,(-2.1,-.1,-.6),(2.1,1.15,.6),.03,900))
def min_all(ps,p):
    d=None
    for q in ps:v=q['f'](p);d=v if d is None else smin(d,v,q['k'])
    return d
if __name__=='__main__':
    for f in (sys.argv[1:] or ['houses','lighthouse','town','nature']):globals()[f]();pickle.dump(OUT,open(f'/home/claude/out/P_{f}.pkl','wb'));OUT.clear()
