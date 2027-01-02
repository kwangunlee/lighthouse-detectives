CW=.006
import numpy as np, bpy, bmesh, io, json, base64
from skimage.measure import marching_cubes
from PIL import Image
from scipy import ndimage
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def rot(rx=0,ry=0,rz=0):
    cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    return (np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])).astype(np.float32)
V=lambda *a:np.array(a,np.float32)
def ell(c,r,R=None):
    c=V(*c);r=V(*r) if np.ndim(r) else V(r,r,r)
    def f(p):
        q=p-c
        if R is not None:q=q@R
        k0=np.sqrt(((q/r)**2).sum(-1))+1e-9;k1=np.sqrt(((q/(r*r))**2).sum(-1))+1e-9
        return k0*(k0-1)/k1
    return f
def cap(a,b,ra,rb=None):
    a=V(*a);b=V(*b);rb=ra if rb is None else rb;ab=b-a;L=float(ab@ab)
    def f(p):
        t=np.clip(((p-a)@ab)/L,0,1);return np.sqrt(((p-a-t[...,None]*ab)**2).sum(-1))-(ra+(rb-ra)*t)
    return f
def chain(pts,rs):
    fs=[cap(pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)]
    return lambda p:np.min([f(p) for f in fs],0)
def tor(c,r,t,R=None,sx=1,sz=1,sy=1):
    c=V(*c)
    def f(p):
        q=p-c
        if R is not None:q=q@R
        d=np.sqrt((q[...,0]/sx)**2+(q[...,2]/sz)**2)-r
        return np.sqrt(d*d+(q[...,1]/sy)**2)-t
    return f
def box(c,h,r=.02,R=None):
    c=V(*c);h=V(*h)-r
    def f(p):
        q=p-c
        if R is not None:q=q@R
        q=np.abs(q)-h
        return np.sqrt((np.maximum(q,0)**2).sum(-1))+np.minimum(q.max(-1),0)-r
    return f
def cut(f,g,k=.02): # f minus g
    return lambda p:-smin(-f(p),g(p),k)
def inter(f,g,k=.02): return lambda p:-smin(-f(p),-g(p),k)
def half(axis,v,s=1): return lambda p:(p[...,axis]-v)*s
def shell(f,t): return lambda p:np.abs(f(p))-t
def grow(f,t): return lambda p:f(p)-t
def union(*fs,k=.0): 
    def g(p):
        d=fs[0](p)
        for f in fs[1:]: d=smin(d,f(p),k)
        return d
    return g
def smin(a,b,k):
    if k<=0:return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def noise(p,s,seed=0):
    rng=np.random.RandomState(seed);g=rng.rand(32,32,32).astype(np.float32)
    return ndimage.map_coordinates(g,(p*s).reshape(-1,3).T%31.999,order=1,mode='grid-wrap').reshape(p.shape[:-1])
class Model:
    def __init__(s,name):s.n=name;s.parts=[];s.paints=[];s.fur=.5
    def add(s,f,col,bone='body',k=.05,fur=1,id=None):s.parts.append(dict(f=f,c=hexc(col),b=bone,k=k,fur=fur,id=id));return s
    def both(s,mk,col,bone,k=.05,fur=1,id=None):
        for S,L in((1,'L'),(-1,'R')):s.add(mk(S),col,bone+L if bone[-1]=='_' else bone,k,fur,id)
        return s
    def paint(s,f,col,soft=.015,ids=None,a=1):s.paints.append(dict(f=f,c=hexc(col),s=soft,ids=ids,a=a));return s
    def d(s,p):
        d=None
        for q in s.parts:
            v=q['f'](p);d=v if d is None else smin(d,v,q['k'])
        return d.astype(np.float32)
    def dists(s,p):return np.stack([q['f'](p) for q in s.parts],-1).astype(np.float32)
def build(M,lo,hi,step=.014,tris=8000,tex=1024,bones=None,ao=1.0,flat=False):
    n=[int((hi[i]-lo[i])/step)+1 for i in range(3)]
    ax=[lo[i]+np.arange(n[i])*step for i in range(3)]
    D=np.empty(n,np.float32)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]):
        D[i]=M.d(np.stack([np.full_like(Y,x),Y,Z],-1).astype(np.float32))
    v,f,_,_=marching_cubes(D,0,spacing=(step,)*3);v=v+np.array(lo)
    me=bpy.data.meshes.new(M.n);me.from_pydata(v.tolist(),[],f[:,::-1].tolist());me.update()
    ob=bpy.data.objects.new(M.n,me);bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    # drop crumbs hidden inside
    m=ob.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/len(f));m.use_symmetry=False
    bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.quads_convert_to_tris();
    bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.006)
    bpy.ops.object.mode_set(mode='OBJECT')
    me=ob.data;nv=len(me.vertices);P=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)
    nl=len(me.loops);li=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',li)
    uv=np.empty(nl*2,np.float32);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    bpy.data.objects.remove(ob)
    # snap to surface & normals
    def grad(p,e=.006):
        g=np.stack([M.d(p+V(*(e if j==i else 0 for j in range(3))))-M.d(p-V(*(e if j==i else 0 for j in range(3)))) for i in range(3)],-1)
        return g/(np.linalg.norm(g,axis=-1,keepdims=True)+1e-9)
    for _ in range(2):
        P=P-grad(P)*np.clip(M.d(P),-.02,.02)[:,None]*.8
    N=grad(P,.01)
    key=np.concatenate([li[:,None].astype(np.int64),np.round(uv*8192).astype(np.int64)],1)
    u,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1)
    vp=P[li[first]];vn=N[li[first]];vu=uv[first];idx=inv.reshape(-1,3)
    # orientation
    a,b,c=vp[idx[:,0]],vp[idx[:,1]],vp[idx[:,2]];fn=np.cross(b-a,c-a)
    if (fn*vn[idx[:,0]]).sum()<0:idx=idx[:,::-1]
    # texture
    T=tex;pos=np.zeros((T,T,3),np.float32);nor=np.zeros((T,T,3),np.float32);msk=np.zeros((T,T),bool)
    U=vu*T-.5
    for t in idx:
        q=U[t];x0,y0=np.floor(q.min(0)-1).astype(int);x1,y1=np.ceil(q.max(0)+1).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,T-1);y1=min(y1,T-1)
        X,Yy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        A,B,C=q;den=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(den)<1e-9:continue
        l0=((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Yy-C[1]))/den;l1=((C[1]-A[1])*(X-C[0])+(A[0]-C[0])*(Yy-C[1]))/den;l2=1-l0-l1
        e=.35/max(1,np.sqrt(abs(den)))+.02;ok=(l0>-e)&(l1>-e)&(l2>-e)
        if not ok.any():continue
        w=np.stack([l0,l1,l2],-1)[ok].astype(np.float32);pos[Yy[ok],X[ok]]=w@vp[t];nor[Yy[ok],X[ok]]=w@vn[t];msk[Yy[ok],X[ok]]=True
    p=pos[msk];nn=nor[msk];nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-9
    cols=[]
    for i in range(0,len(p),200000):
        q=p[i:i+200000];m_=nn[i:i+200000];ds=M.dists(q);mn=ds.min(-1,keepdims=True);w=np.exp(-(ds-mn)/CW);w/=w.sum(-1,keepdims=True)
        C0=np.stack([z['c'] for z in M.parts]);c=w@C0;fur=w@np.array([z['fur'] for z in M.parts],np.float32);near=ds.argmin(-1)
        for pt in M.paints:
            k=np.clip(.5-pt['f'](q)/(2*pt['s']),0,1);k=k*k*(3-2*k)*pt['a']
            if pt['ids']:k=k*np.isin(near,[j for j,z in enumerate(M.parts) if z['id'] in pt['ids']])
            c=c+(pt['c']-c)*k[:,None]
        st=q*V(1,.28,1);fl=(noise(st,46,1)-.5)*.6+(noise(st,90,2)-.5)*.4;big=noise(q,5,3)-.5
        c=c*(1+(fl*.30*fur+big*.10)[:,None]*M.fur*2)
        o=np.zeros(len(q),np.float32)
        for h,wt in((.02,.9),(.05,.9),(.11,.7),(.2,.45)):o+=wt*np.clip(h-M.d(q+m_*h),0,None)/h
        o=np.clip(1-o*.42*ao,.25,1);o=o[:,None]
        o=1-(1-o)*.82;c=c*(o+(1-o)*V(.42,.24,.26)*.9) # warm occlusion
        c=c*(1+.06*np.clip(m_[:,1:2],-1,1))
        cols.append(np.clip(c,0,1))
    im=np.zeros((T,T,3),np.float32);im[msk]=np.concatenate(cols)
    ii=ndimage.distance_transform_edt(~msk,return_distances=False,return_indices=True);im=im[ii[0],ii[1]]
    buf=io.BytesIO();Image.fromarray((im*255).astype(np.uint8)).save(buf,'JPEG',quality=86)
    ds=M.dists(vp);w_=np.exp(-(ds-ds.min(-1,keepdims=True))/.006);w_/=w_.sum(-1,keepdims=True);fl=w_@np.array([z['fur'] if z['fur']>=.3 else 0 for z in M.parts],np.float32)
    for f,r,mn in getattr(M,'trim',[]):
        q=np.clip(f(vp)/r,0,1);fl=fl*(mn+(1-mn)*q)
    out=dict(name=M.n,p=vp,n=vn,uv=vu,i=idx,img=buf.getvalue(),fl=np.clip(fl,0,1))
    if bones:
        names=[b[0] for b in bones];ds=M.dists(vp);W=np.full((len(vp),len(names)),9.,np.float32)
        for j,z in enumerate(M.parts):
            k=names.index(z['b']);W[:,k]=np.minimum(W[:,k],ds[:,j])
        W=np.exp(-(W-W.min(-1,keepdims=True))/.035);o=np.argsort(-W,-1)[:,:4];w=np.take_along_axis(W,o,-1);w/=w.sum(-1,keepdims=True)
        out.update(j=o.astype(np.uint8),w=w,bones=bones)
    print(M.n,len(vp),'v',len(idx),'t',len(out['img'])//1024,'KB',flush=True)
    return out
class Pack:
    def __init__(s):s.h={};s.b=bytearray()
    def put(s,a):
        while len(s.b)%4:s.b+=b'\0'
        o=len(s.b);s.b+=a if isinstance(a,(bytes,bytearray)) else a.tobytes();return [o,len(s.b)-o]
    def mesh(s,m,**meta):
        p=m['p'];lo=p.min(0);hi=p.max(0);sz=(hi-lo).max()+1e-6
        e=dict(nv=len(p),ni=len(m['i'])*3,lo=lo.tolist(),sz=float(sz))
        e['p']=s.put(np.round((p-lo)/sz*65535).astype(np.uint16));e['n']=s.put(np.round(np.clip(m['n'],-1,1)*127).astype(np.int8))
        e['i']=s.put(m['i'].astype(np.uint16 if len(p)<65536 else np.uint32).reshape(-1));e['i32']=len(p)>=65536
        if 'uv' in m:
            e['uv']=s.put(np.round(np.clip(m['uv'],0,1)*65535).astype(np.uint16))
            if 'img' in m:e['img']=s.put(m['img'])
        if 'fl' in m:e['fl']=s.put(np.round(m['fl']*255).astype(np.uint8))
        if 'c' in m:e['c']=s.put(np.round(np.clip(m['c'],0,1)*255).astype(np.uint8))
        if 'j' in m:
            e['j']=s.put(m['j']);w=np.round(m['w']*255).astype(np.int32);w[:,0]+=255-w.sum(-1);e['w']=s.put(w.astype(np.uint8));e['bones']=m['bones']
        e.update(meta);s.h[m['name']]=e
    def save(s,path):
        h=json.dumps(s.h,separators=(',',':')).encode()
        while len(h)%4:h+=b' '
        open(path,'wb').write(np.array([len(h)],np.uint32).tobytes()+h+bytes(s.b));print(path,(len(h)+len(s.b))//1024,'KB')
