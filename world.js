// 마을, 캐릭터, 카메라
let A={},PM={},W,WH,Hm;const COL=[],SPEC={};
const world=new T.Group();scene.add(world);
let RIDE=null,INSIDE=false,SPY=null,GMK=null;
/* 먼바다 섬: k 이름표, n 이름, 자리, 반지름, 언덕 높이, 모양 */
const ISLES=[{k:'palm',n:'야자나무 섬',x:-104,z:46,r:12,t:.5,p:.7},{k:'bounce',n:'통통섬',x:101,z:52,r:11,t:.35,p:2.1},{k:'gull',n:'갈매기섬',x:90,z:-80,r:9.5,t:2.3,p:4.0}];
const sst=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
function isleH(x,z){let h=-4;for(const I of ISLES){const dx=x-I.x,dz=z-I.z;if(Math.abs(dx)>I.r*1.8||Math.abs(dz)>I.r*1.8)continue;const a=Math.atan2(dx,dz),d=Math.hypot(dx,dz)*(1+.10*Math.sin(3*a+I.p)+.05*Math.sin(5*a+I.p*2)),q=-3.2+4.5*(1-sst(I.r*.6,I.r*1.28,d))+I.t*Math.exp(-((d/(I.r*.42))**2));h=Math.max(h,q)}return h}
const isleNear=(x,z)=>ISLES.some(I=>Math.hypot(x-I.x,z-I.z)<I.r*1.9);
/* ---------- 땅 높이 ---------- */
function Hraw(x,z){const S=W.S,N=W.N,u=clamp((x+S)/(2*S)*(N-1),0,N-1.001),v=clamp((z+S)/(2*S)*(N-1),0,N-1.001),i=u|0,j=v|0,a=u-i,b=v-j,q=j*N+i;return lerp(lerp(Hm[q],Hm[q+1],a),lerp(Hm[q+N],Hm[q+N+1],a),b)}
const BR={x:19,z:4,y:0};const brY=x=>BR.y+.95*Math.sin(Math.PI*clamp((x-BR.x)/9.6+.5))+.11;
function ground(x,z,y=99){if(x>200)return 0;if(Math.abs(x)>76||Math.abs(z)>76)return isleH(x,z);let h=Hraw(x,z);if(Math.abs(x-BR.x)<4.9&&Math.abs(z-BR.z)<1.45){const b=brY(x);if(y>b-.8)h=Math.max(h,b)}
  if(Math.abs(x+2)<1.6&&z>48.3&&z<65.6&&y>.2)h=Math.max(h,.96);
  const r=Math.hypot(x-4,z+46);if(r<3.2&&false)h+=.9;return h}
/* ---------- 마을 세우기 ---------- */
const INST=[];const frus=new T.Frustum(),pmx=new T.Matrix4(),sphere=new T.Sphere();
async function buildWorld(buf){const q=unpack(buf);W=q.h;const hq=q.get(Uint16Array,W.h);Hm=new Float32Array(hq.length);for(let i=0;i<hq.length;i++)Hm[i]=hq[i]/65535*13-4;
  const N=W.N,S=W.S,gm=GMK=q.get(Uint8Array,W.grass).slice(),img=await texOf(new Blob([q.get(Uint8Array,W.img)],{type:'image/jpeg'}));W.mapURL=URL.createObjectURL(new Blob([q.get(Uint8Array,W.map)],{type:'image/jpeg'}));img.anisotropy=8;
  // 높이와 잔디를 그래픽 장치용 그림으로
  const hf=new Uint16Array(N*N*4);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*N+i,g=gm[Math.min(255,j/N*256|0)*256+Math.min(255,i/N*256|0)]/255;hf[k*4]=T.DataUtils.toHalfFloat(Hm[k]);hf[k*4+1]=T.DataUtils.toHalfFloat(g);hf[k*4+3]=T.DataUtils.toHalfFloat(1)}
  const ht=new T.DataTexture(hf,N,N,T.RGBAFormat,T.HalfFloatType);ht.minFilter=ht.magFilter=T.LinearFilter;ht.needsUpdate=true;
  // 땅
  const dt=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle='#808080';x.fillRect(0,0,256,256);for(let i=0;i<5200;i++){const a=Math.random()*256,b=Math.random()*256,l=3+Math.random()*7,v=Math.random()<.5;x.strokeStyle=v?`rgba(255,255,220,${.05+Math.random()*.13})`:`rgba(0,20,0,${.05+Math.random()*.13})`;x.lineWidth=1+Math.random();for(const[o,p]of[[0,0],[256,0],[0,256],[-256,0],[0,-256]]){x.beginPath();x.moveTo(a+o,b+p);x.lineTo(a+o+(Math.random()-.5)*4,b+p-l);x.stroke()}}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;return t})();
  const gmT=new T.MeshStandardMaterial({map:img,roughness:.96,envMapIntensity:.30});gmT.onBeforeCompile=s=>{s.uniforms.dt={value:dt};s.fragmentShader='uniform sampler2D dt;\n'+s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\n vec3 dd=texture2D(dt,vUv*56.).rgb;vec3 d2=texture2D(dt,vUv*17.).rgb;diffuseColor.rgb*=.55+.9*dd.g*(.7+.6*d2.g);')};
  const C=5,step=(N-1)/C;for(let cj=0;cj<C;cj++)for(let ci=0;ci<C;ci++){const n=step+1,P=new Float32Array(n*n*3),UV=new Float32Array(n*n*2),NO=new Float32Array(n*n*3),I=[];const hh=(i,j)=>Hm[clamp(j,0,N-1)*N+clamp(i,0,N-1)],e=2*S/(N-1);
    for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=ci*step+i,b=cj*step+j,k=j*n+i;P.set([a*e-S,hh(a,b),b*e-S],k*3);UV.set([a/(N-1),b/(N-1)],k*2);const v=V3(hh(a-1,b)-hh(a+1,b),2*e,hh(a,b-1)-hh(a,b+1)).normalize();NO.set([v.x,v.y,v.z],k*3);if(i<n-1&&j<n-1)I.push(k,k+n,k+1,k+1,k+n,k+n+1)}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('uv',new T.BufferAttribute(UV,2));g.setAttribute('normal',new T.BufferAttribute(NO,3));g.setIndex(I);const m=new T.Mesh(g,gmT);m.receiveShadow=true;world.add(m)}
  // 바다
  WAT.uniforms.ht.value=ht;const wg=new T.PlaneGeometry(700,700,1,1);wg.rotateX(-Math.PI/2);const sea=new T.Mesh(wg,WAT);sea.renderOrder=2;world.add(sea);
  // 잔디
  const gn=9000,gg=new T.InstancedBufferGeometry(),gp=[],gi=[];for(let b=0;b<4;b++){const a=b*1.7+.3,o=gp.length/3,dx=Math.cos(a),dz=Math.sin(a),ox=Math.cos(a*2.3)*.11,oz=Math.sin(a*2.3)*.11;for(const[t,w]of[[0,.045],[.5,.034],[1,0]])for(const s of(w?[-1,1]:[0]))gp.push(ox+dx*w*s,t*(.8+b*.13),oz+dz*w*s);gi.push(o,o+1,o+2,o+1,o+3,o+2,o+2,o+3,o+4)}
  gg.setAttribute('position',new T.Float32BufferAttribute(gp,3));gg.setIndex(gi);const of=new Float32Array(gn*4);for(let i=0;i<gn;i++){const k=i/gn;of.set([(i*.754877666)%1,(i*.569840291)%1,Math.random(),Math.random()],i*4)}gg.setAttribute('o',new T.InstancedBufferAttribute(of,4));gg.instanceCount=gn;
  GRASS.uniforms.ht.value=ht;GRASS.uniforms.gt.value=img;const gr=new T.Mesh(gg,GRASS);gr.frustumCulled=false;gr.receiveShadow=true;world.add(gr);SPEC.grass=gr;
  // 건물과 나무
  W.inst=W.inst.filter(i=>!(i[0]==='boat'&&i[2]>57));const by={};for(const[n,x,z,ry,s,dy]of W.inst){const g=/^h\d/.test(n)?9:/^(tree|pine|palm)/.test(n)?22:38,k=n+'|'+Math.floor((x+75)/g)+'|'+Math.floor((z+75)/g);(by[k]=by[k]||[]).push([x,z,ry,s,dy])}
  const mx=new T.Matrix4(),qq=new T.Quaternion(),Y=V3(0,1,0);BR.y=(Hraw(14.3,4)+Hraw(23.7,4))/2-.08;
  for(const k in by){const n=k.split('|')[0],L=by[k];for(const nn of[n,n+'_g',n+'_l']){if(!PM[nn])continue;const lo=nn.endsWith('_l');const leaf=/^(tree|palm|pine|bush)/.test(n),mat=nn.endsWith('_g')?(n==='lamp'?MAT.glow:n==='lighthouse'?LAMPG:MAT.glass):leaf?MAT.leaf:/^fl\d/.test(n)?MAT.flower:/^(bridge|pier|fountain|lighthouse|cave)$/.test(n)?MAT.item:MAT.prop;
      const m=new T.InstancedMesh(PM[nn].g,mat,L.length),bb=new T.Box3();L.forEach(([x,z,ry,s,dy],i)=>{let y=Hraw(x,z)+dy;if(n==='bridge')y=BR.y;if(n==='pier')y=0;if(n==='boat')y=z>54?-.32:y-.05;if(n==='lighthouse')y=Hraw(4,-43)-.05;if(/^h\d|office/.test(n))y=Math.min(Hraw(x-1.5,z),Hraw(x+1.5,z),Hraw(x,z+1.8),Hraw(x,z))-.06;
        mx.compose(V3(x,y,z),qq.setFromAxisAngle(Y,ry),V3(s,s,s));m.setMatrixAt(i,mx);bb.union(PM[nn].g.boundingBox.clone().applyMatrix4(mx));if(SINGLE.has(n)&&nn===n)SPEC[n+(L.length>1||SPEC[n]?'_'+x:'')]=V3(x,y,z)});
      m.castShadow=!lo&&!/^fl\d|_g$/.test(nn);m.cs=m.castShadow;m.receiveShadow=true;m.frustumCulled=false;world.add(m);const sp=bb.getBoundingSphere(new T.Sphere());INST.push({m,sp,lo:lo?1:PM[n+'_l']&&nn===n?2:0,far:/^fl\d/.test(n)?34:/^(rock3|fence|mailbox|crate|barrel)/.test(n)?70:170})}}
  for(const[n,x,z,,s]of W.inst){const q={tree1:[1.75,.9,3.9],tree2:[1.3,1,4.7],tree3:[1.75,.8,3.6],pine:[1.35,.7,4.4],palm:[2.1,2.3,4],bush:[.95,-1,.95]}[n];if(q){const g=Hraw(x,z);LEAF.push({x:x+(n==='palm'?.4:0),z,r:q[0]*s,y0:g+q[1]*s,y1:g+q[2]*s})}}
  for(const c of W.col)COL.push({x:c[0],z:c[1],r:c.length===3?c[2]:0,w:c[2],d:c[3],ry:c[4]||0,box:c.length===5,R:c.length===3?c[2]:Math.hypot(c[2],c[3])});
  // 풍차 날개, 깃발 글씨, 구름
  const mp=SPEC.mill;SPEC.blades=new T.Mesh(PM.blades.g,MAT.prop);SPEC.blades.castShadow=true;const bh=new T.Group();bh.position.set(mp.x,mp.y+5.15,mp.z);bh.rotation.y=-.7;SPEC.blades.position.z=1.75;bh.add(SPEC.blades);world.add(bh);
  SPEC.clouds=new T.Group();for(let i=0;i<13;i++){const c=new T.Mesh(PM[i%2?'cloud1':'cloud2'].g,MAT.cloud),a=i*.48+.2,r=120+((i*37)%50);c.position.set(Math.sin(a*1)*r,34+(i*17)%26,Math.cos(a)*r);c.scale.setScalar(5+(i*7)%5);c.rotation.y=i;SPEC.clouds.add(c)}world.add(SPEC.clouds);
  const lh=SPEC.lighthouse;SPEC.lamp=new T.Group();SPEC.lamp.position.set(lh.x,lh.y+14.1,lh.z);world.add(SPEC.lamp);SPEC.star=new T.Mesh(PM.star.g,MAT.star);SPEC.star.scale.setScalar(.85);SPEC.lamp.add(SPEC.star);
  SPEC.beam=new T.Group();SPEC.beam.rotation.order='YXZ';for(const s of[1,-1]){const g=new T.CylinderGeometry(5.2,.5,70,28,1,true);g.translate(0,35,0);g.rotateX(Math.PI/2*s);const b=new T.Mesh(g,BEAM);b.renderOrder=6;SPEC.beam.add(b)}SPEC.lamp.add(SPEC.beam);
  const jet=new T.Points(new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(new Float32Array(90*3),3)),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:U.t,c:{value:new T.Color('#dff6ff')},px:PXR},vertexShader:'uniform float t,px;void main(){float i=float(gl_VertexID);float a=i*2.399,k=fract(t*.75+i*.137);vec3 p=vec3(sin(a)*(.15+k*1.1),2.4+k*1.9-k*k*4.1+.0,cos(a)*(.15+k*1.1));if(mod(i,2.)>.5)p=vec3(sin(a)*(1.1+k*.55),1.68-k*k*1.25,cos(a)*(1.1+k*.55));vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=px*.13/-m.z;}',fragmentShader:'uniform vec3 c;void main(){float d=length(gl_PointCoord-.5);if(d>.5)discard;gl_FragColor=vec4(c,.75*(1.-d*1.4));}'}));jet.position.copy(SPEC.fountain);jet.frustumCulled=false;world.add(jet);
  const pool=(r,y)=>{const m=new T.Mesh(new T.CircleGeometry(r,36),new T.MeshStandardMaterial({color:'#4cc4e8',roughness:.08,transparent:true,opacity:.86}));m.rotation.x=-Math.PI/2;m.position.copy(SPEC.fountain);m.position.y+=y;world.add(m)};pool(2.12,.5);pool(1.02,1.66);
  const sg=label('등대마을',1024,220,'#5b3a24');const sm=new T.Mesh(new T.PlaneGeometry(2.7,.58),new T.MeshStandardMaterial({map:sg,transparent:true,roughness:.9}));sm.position.set(.4,Hraw(.4,24.5)+3.15,24.68);world.add(sm);const s2=sm.clone();s2.rotation.y=Math.PI;s2.position.z=24.36;const o2=label('탐정 사무소',1024,220,'#5b3a24'),so=new T.Mesh(new T.PlaneGeometry(1.75,.37),new T.MeshStandardMaterial({map:o2,transparent:true,roughness:.9}));const of2=new T.Group();of2.position.copy(SPEC.office);of2.rotation.y=-.72;so.position.set(.95,2.92,2.43);of2.add(so);world.add(of2);
}
const SINGLE=new Set('lighthouse fountain mill cave bell office bridge pier arch stall stall2 mush mound'.split(' '));
const PXR={value:800};
function label(t,w,h,c){const k=document.createElement('canvas');k.width=w;k.height=h;const x=k.getContext('2d');x.font=`${h*.78}px Jua,"Apple SD Gothic Neo","Noto Sans KR",sans-serif`;x.textAlign='center';x.textBaseline='middle';x.fillStyle=c;x.fillText(t,w/2,h*.54,w*.96);const q=new T.CanvasTexture(k);q.encoding=T.sRGBEncoding;q.anisotropy=4;return q}
/* ---------- 바다, 잔디, 등대 불빛 재질 ---------- */
const FOGU={fc:{value:new T.Color()},fn:{value:40},ff:{value:160}};
const WAT=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:U.t,ht:{value:null},sd:SKY.uniforms.sd,sc:SKY.uniforms.sc,sk:SKY.uniforms.b,hz:SKY.uniforms.c,dk:{value:new T.Color('#0f7fae')},sh:{value:new T.Color('#4fd8de')},am:{value:1},isl:{value:ISLES.map(I=>new T.Vector4(I.x,I.z,I.r,0))},isp:{value:ISLES.map(I=>new T.Vector2(I.p,0))},...FOGU},
  vertexShader:'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:`varying vec3 w;uniform float t,am,fn,ff;uniform sampler2D ht;uniform vec3 sd,sc,sk,hz,dk,sh,fc;uniform vec4 isl[3];uniform vec2 isp[3];
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float wv(vec2 p){return n(p*.55+t*vec2(.35,.22))*.6+n(p*1.3-t*vec2(.3,.45))*.3+n(p*3.1+t*vec2(.7,-.5))*.13;}
  void main(){vec2 uv=(w.xz+75.)/150.;float g=-4.;if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.)g=texture2D(ht,uv).r;for(int i=0;i<3;i++){vec2 q=w.xz-isl[i].xy;float R=isl[i].z,an=atan(q.x,q.y),d=length(q)*(1.+.10*sin(3.*an+isp[i].x)+.05*sin(5.*an+isp[i].x*2.));g=max(g,-3.2+4.5*(1.-smoothstep(R*.6,R*1.28,d)));}float dp=-g;float ds=length(cameraPosition-w);
  float e=.12+ds*.004;float a=wv(w.xz),b=wv(w.xz+vec2(e,0.)),c=wv(w.xz+vec2(0.,e));float fl=1./(1.+ds*.022);vec3 N=normalize(vec3((a-b)/e*.30*fl,1.,(a-c)/e*.30*fl));vec3 V=normalize(cameraPosition-w);
  float fr=.03+.55*pow(1.-max(dot(V,N),0.),4.);vec3 col=mix(sh,dk,smoothstep(.1,2.7,dp+a*.5-.2))*am;col=mix(col,mix(hz,sk,.55),fr*.8);vec3 H=normalize(V+sd);col+=sc*pow(max(dot(N,H),0.),260.)*2.4*fl;
  float band=dp*3.1-t*.55+n(w.xz*.7)*1.6;float fo=smoothstep(.72,.95,fract(band))*smoothstep(1.5,.15,dp)*smoothstep(.25,.6,n(w.xz*2.2+t*.2));fo=max(fo,smoothstep(.20,.02,dp+sin(t*1.1+w.x*.3)*.05+(n(w.xz*2.6+t*.3)-.5)*.16));col=mix(col,vec3(.97,1.,1.)*(am*.75+.25),clamp(fo,0.,1.)*.85);
  float al=mix(.52,.93,smoothstep(.0,1.5,dp));al=mix(al,1.,smoothstep(1.3,2.7,dp));al=max(al,fo*.9);al=max(al,fr);float fg=smoothstep(fn,ff,ds);col=mix(col,fc,fg);gl_FragColor=vec4(col,mix(al,1.,fg));
  #include <tonemapping_fragment>
  #include <encodings_fragment>
  }`});
const GRASS=new T.ShaderMaterial({side:T.DoubleSide,lights:true,uniforms:T.UniformsUtils.merge([T.UniformsLib.lights,{pp:{value:V3()},ht:{value:null},gt:{value:null},rg:{value:15},bn:{value:V3()}}]),
  vertexShader:`attribute vec4 o;uniform float uT,rg;uniform vec3 pp,bn;uniform sampler2D ht;varying vec2 gu;varying float tp,fd;varying float vr;
  #include <common>
  #include <shadowmap_pars_vertex>
  void main(){float D=rg*2.;vec2 b=o.xy*D;vec2 c=b+floor((pp.xz-b)/D+.5)*D;gu=(c+75.)/150.;vec2 g=texture2D(ht,gu).rg;vec2 dv=c-pp.xz;float q=length(dv);float s=smoothstep(rg,rg*.72,q)*smoothstep(1.3,3.4,length(vec3(c.x,g.x+.3,c.y)-cameraPosition))*smoothstep(.35,.9,g.y+o.z*.3-.1);float a=o.w*6.28;vec3 p=position;p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*p.xz;float H=(.13+.14*o.z)*s;p.y*=H;p.xz*=s*(.8+.5*o.z);
  float w=sin(uT*1.9+c.x*.5+c.y*.35)*.07+sin(uT*3.7+c.x*1.7)*.025;float y2=position.y*position.y;p.x+=w*y2;p.z+=w*.6*y2;vec2 bv=c-bn.xz;float bd=length(bv);float bk=smoothstep(.75,.15,bd)*position.y;p.xz+=normalize(bv+.001)*bk*.22;p.y*=1.-bk*.55;
  tp=position.y;vr=o.z;vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedNormal=normalMatrix*objectNormal;vec4 worldPosition=vec4(c.x+p.x,g.x+p.y-.02,c.y+p.z,1.);vec4 mv=viewMatrix*worldPosition;fd=-mv.z;if(s<.02)mv.xyz=vec3(0.,0.,1e4);gl_Position=projectionMatrix*mv;
  #include <shadowmap_vertex>
  }`,
  fragmentShader:`uniform sampler2D gt;uniform vec3 fc;uniform float fn,ff;varying vec2 gu;varying float tp,fd,vr;
  #include <common>
  #include <packing>
  #include <lights_pars_begin>
  #include <shadowmap_pars_fragment>
  #include <shadowmask_pars_fragment>
  void main(){vec3 b=texture2D(gt,gu).rgb;float s=getShadowMask();vec3 L=ambientLightColor+mix(hemisphereLights[0].groundColor,hemisphereLights[0].skyColor,.9)+directionalLights[0].color*max(directionalLights[0].direction.y*0.+.72,0.)*s;
  vec3 c=b*mix(.62,1.25+.35*vr,tp);c=mix(c,c*vec3(1.12,1.08,.7),tp*.5);c*=L*.318*1.10;c=mix(c,fc,smoothstep(fn,ff,fd));gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <encodings_fragment>
  }`});Object.assign(GRASS.uniforms,{uT:U.t,...FOGU});
const BEAM=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{k:{value:0},c:{value:new T.Color('#ffe9a8')}},vertexShader:'varying vec3 p;varying vec3 n,v;void main(){p=position;n=normalize(normalMatrix*normal);vec4 m=modelViewMatrix*vec4(position,1.);v=normalize(-m.xyz);gl_Position=projectionMatrix*m;}',fragmentShader:'varying vec3 p,n,v;uniform float k;uniform vec3 c;void main(){float l=length(p)/70.;float f=pow(abs(dot(normalize(n),normalize(v))),1.6);gl_FragColor=vec4(c*k*f*pow(1.-clamp(l,0.,1.),1.3)*.9,1.);}'});
const LAMPG=new T.MeshStandardMaterial({color:'#cfeeff',transparent:true,opacity:.22,roughness:.05,depthWrite:false});
/* ---------- 시간과 날씨 ---------- */
const TODS={
 day:{a:'#1f7fdc',b:'#74c6f7',c:'#cfeefb',sd:[-.5,.75,.42],sc:'#fff1cf',sl:'#fff0d2',si:2.05,hs:'#b4dcff',hg:'#a09a78',hi:.74,fc:'#bfe3f2',fn:60,ff:200,st:0,gl:0,am:1,ex:.93,rim:'#cfe6ff',w:['#0c7fc0','#45dbe0']},
 sunset:{a:'#4a5fb5',b:'#f3a07e',c:'#ffd9a0',sd:[-.72,.30,.35],sc:'#ffb070',sl:'#ffb978',si:2.5,hs:'#c5a5d8',hg:'#8a7a5a',hi:.78,fc:'#f5c6a4',fn:45,ff:185,st:.15,gl:1,am:.78,ex:1,rim:'#ffc59a',w:['#2f6f9f','#7fc6c8']},
 night:{a:'#0c1440',b:'#26387d',c:'#4f68ac',sd:[.45,.62,.4],sc:'#9fb6ff',sl:'#a9bdff',si:1.05,hs:'#7f95e6',hg:'#39406a',hi:.80,fc:'#3a4d8c',fn:30,ff:140,st:1,gl:2.4,am:.36,ex:1.12,rim:'#a9baff',w:['#12386f','#2f6f9a']},
 storm:{a:'#10162e',b:'#2b3a5e',c:'#4b5a7a',sd:[.3,.7,.5],sc:'#54608a',sl:'#8ea0d0',si:.8,hs:'#7f8fc0',hg:'#3a4050',hi:.85,fc:'#39466a',fn:16,ff:85,st:0,gl:2.2,am:.30,ex:1.14,rim:'#8ea0d8',w:['#16324f','#35607a']},
 fog:{a:'#9fb4c4',b:'#c3d2d8',c:'#dde6e6',sd:[-.3,.8,.4],sc:'#fff6e0',sl:'#fff4e4',si:1.15,hs:'#dfeaf0',hg:'#98a394',hi:1.0,fc:'#cfdadd',fn:7,ff:46,st:0,gl:1.2,am:.8,ex:.95,rim:'#ffffff',w:['#6f9fb0','#a0c8cc']},
 dawn:{a:'#5b86cf',b:'#f7c3b0',c:'#ffe8bd',sd:[.72,.34,-.3],sc:'#ffd08a',sl:'#ffd9a5',si:2.4,hs:'#d5cdf0',hg:'#94906a',hi:.85,fc:'#f7dcc4',fn:45,ff:190,st:0,gl:.5,am:.9,ex:1,rim:'#ffdcb5',w:['#3f86b0','#8fd8d4']}};
const tod={n:'day',cur:null,to:null,t:1,d:1};const TC=['a','b','c','sc','sl','hs','hg','fc','rim'];
const tv=o=>{const r={};for(const k in o)r[k]=TC.includes(k)?new T.Color(o[k]):k==='w'?o.w.map(c=>new T.Color(c)):Array.isArray(o[k])?o[k].slice():o[k];return r};
function setTod(n,d=0){if(window.FFM)d=0;tod.n=n;tod.to=tv(TODS[n]);if(!d||!tod.cur){tod.cur=tv(TODS[n]);tod.t=1;applyTod(tod.cur)}else{tod.from=tod.cur;tod.t=0;tod.d=d}}
function applyTod(c){const u=SKY.uniforms;u.a.value.copy(c.a);u.b.value.copy(c.b);u.c.value.copy(c.c);u.sc.value.copy(c.sc);u.sd.value.set(...c.sd).normalize();u.st.value=c.st;sun.color.copy(c.sl);sun.intensity=c.si;hemi.color.copy(c.hs);hemi.groundColor.copy(c.hg);hemi.intensity=c.hi*.80;scene.fog.color.copy(c.fc);scene.fog.near=c.fn;scene.fog.far=c.ff;FOGU.fc.value.copy(c.fc);FOGU.fn.value=c.fn;FOGU.ff.value=c.ff;U.rim.value.copy(c.rim);WAT.uniforms.am.value=c.am;WAT.uniforms.dk.value.copy(c.w[0]);WAT.uniforms.sh.value.copy(c.w[1]);MAT.glass.emissiveIntensity=c.gl*.9;MAT.glow.emissiveIntensity=.15+c.gl*1.5;expo=c.ex;GL=c.gl;MAT.cloud.emissive.copy(c.c);MAT.cloud.emissiveIntensity=c.am*.35;MAT.cloud.color.copy(c.am>.6?WHITE:c.hs)}
let GL=0;const WHITE=new T.Color('#fff');
function todTick(dt){if(tod.t<1){tod.t=Math.min(1,tod.t+dt/tod.d);const a=tod.from,b=tod.to,k=ease(tod.t),c={};for(const q in b)c[q]=TC.includes(q)?a[q].clone().lerp(b[q],k):q==='w'?a.w.map((x,i)=>x.clone().lerp(b.w[i],k)):Array.isArray(b[q])?a[q].map((x,i)=>lerp(x,b[q][i],k)):lerp(a[q],b[q],k);tod.cur=c;applyTod(c)}}
/* ---------- 하늘빛 반사 ---------- */
const ENV={t:null,k:''};function envFor(){const k=tod.n;if(ENV.k===k)return;ENV.k=k;const s=new T.Scene(),d=new T.Mesh(dome.geometry,SKY),c=TODS[k];s.add(d);const g=new T.Mesh(new T.CircleGeometry(280,24).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:new T.Color(c.hg).multiplyScalar(c.am*.75)}));g.position.y=-14;s.add(g);const P=new T.PMREMGenerator(R),tm=R.toneMapping;R.toneMapping=T.NoToneMapping;const q=P.fromScene(s,.02,1,400);R.toneMapping=tm;if(ENV.t)ENV.t.dispose();ENV.t=q;scene.environment=q.texture;P.dispose();scene.add(dome)}
/* ---------- 복슬복슬한 털 ---------- */
const FURS={};
function furOf(k,FURN){const q=A[k];q.fur=q.fur||{};if(q.fur[FURN])return q.fur[FURN];const[L,D,Cl]=FURS[k],g=new T.InstancedBufferGeometry();for(const n in q.g.attributes)g.setAttribute(n,q.g.attributes[n]);g.setIndex(q.g.index);g.instanceCount=FURN;const m=new T.MeshLambertMaterial({map:q.tex});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uT:U.t,rimC:U.rim});s.vertexShader='attribute float fl;uniform float uT;varying vec3 vR;varying float vL,vF;\n'+s.vertexShader.replace('#include <begin_vertex>',`vL=(float(gl_InstanceID)+1.)/${FURN}.;vF=fl;vR=position;vec3 nn=normalize(normal);vec3 transformed=position+nn*fl*${L.toFixed(3)}*vL+vec3(sin(uT*1.7+position.y*6.)*.10,-.42,-.10)*fl*${L.toFixed(3)}*vL*vL;`);
    s.fragmentShader='uniform vec3 rimC;varying vec3 vR;varying float vL,vF;\nvec3 h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
      if(vF<.42)discard;{vec3 g=vR*${D.toFixed(1)};g+=vec3(sin(vR.y*34.+vR.x*21.),cos(vR.x*29.),sin(vR.z*31.+vR.y*17.))*vL*${Cl.toFixed(2)};vec3 c=floor(g),h=h3(c);float l=length(fract(g)-.5-(h-.5)*.35);float hh=.42+.58*h.x;if(vL>hh||l>.60*(1.-vL/hh*.82))discard;float lu=dot(diffuseColor.rgb,vec3(.3,.6,.1));diffuseColor.rgb*=mix(mix(.84,.94,smoothstep(.15,.6,lu)),1.06,pow(vL,.75))*(.96+.08*h.y);}`).replace('#include <output_fragment>','float rf=pow(1.-clamp(dot(normalize(vViewPosition),normalize(vNormal)),0.,1.),2.6);outgoingLight*=1.16;outgoingLight+=rimC*rf*(diffuseColor.rgb*.9+.06)*vL*.9;\n#include <output_fragment>')};
  m.customProgramCacheKey=()=>'fur'+k+FURN;return q.fur[FURN]={g,m}}
/* ---------- 등장인물 ---------- */
const IRIS={bori:'#a8592e',huhu:'#d98a2a',kong:'#4f9a4a',toto:'#3f86cf',mei:'#a06a3a',mole:'#8a5a58',dalsu:'#5f86a8',peli:'#3f8fcf',crab:'#3f9a5a',whale:'#3f74cf',duck:'#7a4a2a'},LID={bori:'#bb7c48',huhu:'#f3e2c8',kong:'#9be07c',toto:'#9fc6ef',mei:'#fff1dc',mole:'#8f7180',dalsu:'#b5aaa0',peli:'#ffffff',crab:'#ff8a70',whale:'#6fabf0',duck:'#ffe04f'},EYES={};
/* 까맣고 동그란 눈: 아래쪽만 은은하게 물들고 반짝이는 점 두 개 */
function eyeOf(k){if(EYES[k])return EYES[k];const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle='#1c1014';x.fillRect(0,0,256,256);let g=x.createRadialGradient(128,214,8,128,196,96);g.addColorStop(0,IRIS[k]);g.addColorStop(.55,IRIS[k]+'aa');g.addColorStop(1,IRIS[k]+'00');x.fillStyle=g;x.fillRect(0,0,256,256);x.fillStyle='#fff';x.beginPath();x.ellipse(92,76,37,42,-.25,0,7);x.fill();x.globalAlpha=.92;x.beginPath();x.ellipse(168,178,17,19,-.2,0,7);x.fill();x.globalAlpha=.6;x.beginPath();x.arc(150,60,9,0,7);x.fill();const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return EYES[k]=new T.MeshStandardMaterial({map:t,roughness:.22,emissiveMap:t,emissive:'#fff',emissiveIntensity:.5,envMapIntensity:.35})}
const lidG=new T.SphereGeometry(1,20,12,0,Math.PI*2,0,Math.PI/2),LIDM={};const lidOf=k=>LIDM[k]||(LIDM[k]=patch(new T.MeshStandardMaterial({color:LID[k],roughness:.85,side:T.DoubleSide}),{rim:.4}));
const eyeTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d');const g=x.createRadialGradient(64,82,6,64,64,64);g.addColorStop(0,'#7a4a2c');g.addColorStop(.45,'#3a2018');g.addColorStop(.8,'#150c10');g.addColorStop(1,'#0c070b');x.fillStyle=g;x.fillRect(0,0,128,128);x.fillStyle='#fff';x.beginPath();x.ellipse(45,40,17,20,-.3,0,7);x.fill();x.globalAlpha=.85;x.beginPath();x.arc(84,86,8,0,7);x.fill();const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;return t})();
const EYE=new T.MeshStandardMaterial({map:eyeTex,roughness:.12,emissiveMap:eyeTex,emissive:'#fff',emissiveIntensity:.35}),DARK=new T.MeshStandardMaterial({color:'#4a1f26',roughness:.8}),TONG=new T.MeshStandardMaterial({color:'#ff7f8e',roughness:.7}),LINE=new T.MeshStandardMaterial({color:'#3a2024',roughness:.8});
const eyeG=(()=>{const g=new T.SphereGeometry(1,24,16),p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,.5+p.getX(i)*.5,.5+p.getY(i)*.5);return g})();
const arcG=(a0,a1,r,t)=>new T.TorusGeometry(r,t,6,14,a1-a0).rotateZ(a0);
class Actor{
  constructor(k,o={}){const{g,e}=A[k];this.k=k;this.e=e;this.o=new T.Group();this.in=new T.Group();this.o.add(this.in);
    if(!A[k].mat){A[k].mat=patch(new T.MeshStandardMaterial({map:A[k].tex,emissiveMap:A[k].tex,emissive:'#ffffff',emissiveIntensity:.20,roughness:k==='kong'||k==='whale'||k==='crab'?.62:.92}),{rim:.55})}
    const B=e.bones.map(b=>{const q=new T.Bone();q.name=b[0];q.w=V3(...b[2]);return q});e.bones.forEach((b,i)=>{if(b[1]>=0){B[b[1]].add(B[i]);B[i].position.copy(B[i].w).sub(B[b[1]].w)}else B[i].position.copy(B[i].w)});
    const m=new T.SkinnedMesh(g,A[k].mat);m.add(B[0]);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;this.in.add(m);m.bind(new T.Skeleton(B));this.m=m;this.b={};B.forEach(b=>{this.b[b.name]=b;b.r0=b.position.clone()});
    const hb=this.b[k==='whale'?'body':'head'],hw=hb.w;this.eyes=[];this.happy=[];const[x,y,z,w,h]=e.eye;
    for(const s of[-1,1]){const p=new T.Group();p.position.set(x*s-hw.x,y-hw.y,z-hw.z);const[ex,ey,ez]=e.en;p.rotation.order='YXZ';p.rotation.y=Math.atan2(ex*s,ez)*(k==='crab'?.35:.92);p.rotation.x=-Math.asin(clamp(ey,-1,1))*.8;p.translateZ(-w*.10);const q=new T.Mesh(eyeG,eyeOf(k));q.scale.set(w,h,w*.34);const lid=new T.Mesh(lidG,lidOf(k));lid.scale.set(w*1.07,h*1.05,w*.48);lid.rotation.x=-.9;const ln=new T.Mesh(arcG(.28,Math.PI-.28,1,.055),LINE);ln.scale.set(w*1.02,h*1.0,w*1.2);ln.position.z=w*.14;ln.visible=k==='mei';ln.rotation.z=-s*.14;p.add(lid,ln);q.lid=lid;q.ln=ln;const hp=new T.Mesh(arcG(.35,Math.PI-.35,w*.95,w*.19),LINE);hp.position.set(0,-h*.3,w*.42);hp.visible=false;p.add(q,hp);hb.add(p);this.eyes.push(q);this.happy.push(hp);q.h=h}
    if(FURS[k]){this.fur=[8,4].map(n=>{const F=furOf(k,n),f=new T.SkinnedMesh(F.g,F.m);f.bind(m.skeleton,m.bindMatrix);f.frustumCulled=false;f.receiveShadow=true;this.in.add(f);return f})}
    if(e.mouth){const[mx,my,mz,mw]=e.mouth;const p=new T.Group();p.position.set(mx-hw.x,my-hw.y,mz-hw.z);const wm=k==='bori'||k==='toto',sm=new T.Group();for(const q of wm?[-1,1]:[0]){const l=new T.Mesh(arcG(Math.PI+(wm?.15:.35),Math.PI*2-(wm?.15:.35),mw*(wm?.34:.62),mw*.125),LINE);l.position.x=q*mw*.34;sm.add(l)}sm.position.y=mw*.35;const op=new T.Group(),d=new T.Mesh(eyeG,DARK),t=new T.Mesh(eyeG,TONG);d.scale.set(mw*.62,mw*.6,mw*.25);t.scale.set(mw*.4,mw*.28,mw*.2);t.position.set(0,-mw*.26,mw*.09);op.add(d,t);op.visible=false;p.add(sm,op);hb.add(p);this.mo=op;this.sm=sm}
    if(e.nose){const[nx,ny,nz,nw,nh,nc]=e.nose,n=new T.Mesh(eyeG,new T.MeshStandardMaterial({color:nc,roughness:.28,envMapIntensity:.6})),gl=new T.Mesh(eyeG,new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.75}));n.scale.set(nw,nh,nh*.9);n.position.set(nx-hw.x,ny-hw.y,nz-hw.z);gl.scale.set(nw*.26,nh*.20,nh*.2);gl.position.set(nx-hw.x-nw*.28,ny-hw.y+nh*.45,nz-hw.z+nh*.66);hb.add(n,gl)}
    this.hm=new T.Group();const H=e.hat;this.hm.position.set(H[0]-hw.x,H[1]-hw.y,H[2]-hw.z);this.hm.scale.setScalar(H[3]/.40);hb.add(this.hm);
    Object.assign(this,{x:0,z:0,y:0,vy:0,ry:0,sp:0,ph:Math.random()*9,act:null,at:0,talk:0,mood:'',sq:1,sqv:0,air:false,look:null,bt:Math.random()*4,idle:Math.random()*10,scale:1,vis:true});this.o.visible=false;scene.add(this.o);this.carry=null;this.cur={}}
  hat(n){this.hm.clear();if(n){const q=A['hat_'+n];if(!q.mat)q.mat=patch(new T.MeshStandardMaterial({map:q.tex,roughness:.75}),{rim:.6});const m=new T.Mesh(q.g,q.mat);m.castShadow=true;if(n==='crown')m.scale.setScalar(.82);m.rotation.x=-.06;this.hm.add(m)}this.hn=n}
  show(x,z,ry=0,y){this.o.visible=true;this.x=x;this.z=z;this.ry=ry;this.y=y??Math.max(ground(x,z),this.k==='whale'?-.35:-9);this.vy=0;this.sp=0;this.act=null;this.mood='';this.talk=0;this.path=null;this.look=null;this.sync(0);return this}
  hide(){this.o.visible=false;this.path=null;return this}
  do(a,t=1.6){this.act=a;this.at=0;this.al=t;return this}
  sync(dt){this.o.position.set(this.x,this.y,this.z);this.o.rotation.y=this.ry;this.o.scale.setScalar(this.scale)}
  anim(dt){if(!this.o.visible)return;const b=this.b,t=(this.idle+=dt),sp=this.sp,run=clamp(sp/4.5,0,1.25),whale=this.k==='whale',bird=this.k==='huhu'||this.k==='peli'||this.k==='duck';
    this.ph+=dt*(3.5+sp*1.75)*(sp>.1?1:0);const s=Math.sin(this.ph),c=Math.cos(this.ph),L={};const S=(n,x=0,y=0,z=0)=>{L[n]=[x,y,z]};
    let by=0,bx=.02+run*.16,bz=0,hx=Math.sin(t*1.3)*.025-run*.1,hy=Math.sin(t*.45)*.13*(1-run),hz=Math.sin(t*.8)*.03,rel=bird?.10:.38,ax=s*run*.85,lx=s*run*.95;
    by=Math.abs(c)*run*.085+Math.sin(t*2.4)*.007;bz=s*run*.10;hz-=s*run*.09;hx+=Math.abs(c)*run*.05;rel+=run*.30;if(bird){bz=s*run*.16;rel+=run*.2+Math.sin(t*2)*.02}
    let aL=[-ax*(bird?.2:1),0,-rel],aR=[ax*(bird?.2:1),0,rel];
    if(this.air||this.hov){if(this.hov)this.glide=true;aL=[-.3,0,bird?1.1+Math.sin(t*(this.glide?16:10))*.55:1.0];aR=[-.3,0,-aL[2]];lx=.5;hx-=.12}
    if(this.swim){bx=.86;bz=0;by=-.02+Math.sin(t*2.6)*.045;hx=-.74;hz=Math.sin(t*2.6)*.06;aL=[-1.2+Math.sin(t*5)*.7,0,.9];aR=[-1.2+Math.sin(t*5)*.7,0,-.9];lx=Math.sin(t*9)*.5}
    if(this.talk>0){hx+=Math.sin(t*9)*.05;hz+=Math.sin(t*3.1)*.09;by+=Math.abs(Math.sin(t*6.2))*.022;aR[0]-=.55+Math.sin(t*4.3)*.28;aR[2]-=.15;aL[0]-=.12+Math.sin(t*3.7+1)*.12}
    if(this.carry){aL=[-1.45,0,.18];aR=[-1.45,0,-.18]}
    const a=this.act;if(a){const q=(this.at+=dt),e=Math.min(1,q*5)*Math.min(1,(this.al-q)*5);
      if(a==='wave'){aR=[-.25*e,0,lerp(aR[2],-1.98+Math.sin(q*13)*.36,e)];hz-=.1*e;by+=.01}
      if(a==='cheer'){aL=[0,0,lerp(aL[2],1.98+Math.sin(q*16)*.24,e)];aR=[0,0,-aL[2]];by+=Math.abs(Math.sin(q*7.5))*.24*e;hx-=.2*e}
      if(a==='think'){aR=[lerp(aR[0],-1.75,e),0,lerp(aR[2],.5,e)];hz+=.14*e;hx+=.05*e}
      if(a==='sad'){hx+=.45*e;bx+=.1*e;aL[0]+=.15}
      if(a==='look'){bx+=.42*e;hx+=.12*e;aR=[lerp(aR[0],-1.2,e),0,aR[2]]}
      if(a==='drum'){const k=Math.sin(q*12);aL=[-1.1+k*.5,0,-.1];aR=[-1.1-k*.5,0,.1];by+=Math.abs(k)*.03}
      if(a==='point'){aR=[lerp(aR[0],-1.55,e),0,lerp(aR[2],-.12,e)]}
      if(a==='sleep'){bx=-.15;hx=.45+Math.sin(t*1.4)*.05;this.zz=1}
      if(a==='shake'){hy=Math.sin(q*14)*.3*e}
      if(a==='nod'){hx+=Math.sin(q*12)*.18*e}
      if(q>=this.al){this.act=null}}
    if(this.look){const d=angd(this.ry,Math.atan2(this.look.x-this.x,this.look.z-this.z));hy=clamp(d,-.75,.75)*.85}
    if(whale){S('body',Math.sin(t*1.1)*.05,0,0);S('tail1',Math.sin(t*2)*.20,0,0);S('tail2',Math.sin(t*2-.9)*.32,0,0);S('arm_L',0,0,Math.sin(t*1.7)*.22);S('arm_R',0,0,-Math.sin(t*1.7)*.22)}
    else{S('body',bx,0,bz);S('head',hx,hy,hz);S('arm_L',...aL);S('arm_R',...aR);S('leg_L',this.air?.5:lx,0,0);S('leg_R',this.air?-.3:-lx,0,0);S('ear_L',0,0,Math.sin(t*.9)*.05-run*.1*s);S('ear_R',0,0,-Math.sin(t*.9)*.05-run*.1*s);S('tail1',-.05+run*.1,Math.sin(t*(2+run*5))*(.22+run*.15),0);S('tail2',.08,Math.sin(t*(2+run*5)-.8)*.3,0)}
    const k=dt?1-Math.exp(-14*dt):1;for(const n in L){const q=b[n];if(!q)continue;const r=q.rotation,l=L[n];r.x+=(l[0]-r.x)*k;r.y+=(l[1]-r.y)*k;r.z+=(l[2]-r.z)*k}
    if(!whale&&this.k!=='crab')for(const[n,d]of[['arm_L',1],['arm_R',-1]]){const q=b[n],u=clamp((Math.abs(q.rotation.z)-1.15)/.8);q.position.x=q.r0.x+d*.13*u;q.position.y=q.r0.y+.05*u;q.position.z=q.r0.z+.07*u;q.scale.setScalar(1+.42*u)}
    b.body.position.y=b.body.r0.y+by;this.sqv+=(1-this.sq)*260*dt;this.sqv*=Math.exp(-11*dt);this.sq=clamp(this.sq+this.sqv*dt,.6,1.4);{const br=1+Math.sin(t*2.4)*.010+(run>.1?(Math.abs(c)-.5)*.055*run:0)+(this.talk>0?Math.sin(t*12.4)*.008:0),q=this.sq*br,w=1/Math.sqrt(q);this.in.scale.set(w,q,w)}this.sy=damp(this.sy||0,this.swim?.30:0,8,dt||.016);this.in.position.y=this.sy;
    const hp=this.mood==='happy'||a==='cheer',sl=a==='sleep'||this.mood==='sleep';this.bt-=dt;let o=1;if(this.bt<0){o=Math.abs(this.bt+.08)/.08;if(this.bt<-.16)this.bt=1.5+Math.random()*4}this.eyes.forEach((q,i)=>{const sh=!hp&&!sl,cl=this.mood==='sad'?.74:1,op=clamp(o,0,1)*cl;q.visible=sh;q.lid.visible=false;q.scale.y=q.h*Math.max(.09,op);q.position.y=-(1-op)*q.h*.18;q.ln.visible=sh&&o>.9&&this.k==='mei'&&cl===1;q.lid.rotation.x=lerp(1.5,-1.22,op);this.happy[i].visible=hp||sl;this.happy[i].rotation.z=sl?Math.PI:0});
    if(this.mo){const tk=this.talk>0;this.mo.visible=tk||a==='cheer';this.sm.visible=!this.mo.visible;this.sm.rotation.z=this.mood==='sad'||a==='sad'?Math.PI:0;this.sm.position.y=this.e.mouth[3]*(this.mood==='sad'||a==='sad'?-.35:.35);if(tk)this.mo.scale.y=VO.src?.16+VO.lv*1.35:.35+Math.abs(Math.sin(t*13))*.85+Math.sin(t*7)*.1;else this.mo.scale.y=1}
    if(this.carry){this.carry.position.set(0,.06,.56)}this.sync(dt)}}
/* ---------- 부딪힘과 움직임 ---------- */
const LOWCOL=[]; // 이야기용 임시 장애물 {x,z,r,h}
function collide(p,r,y){for(const c of COL){const dx=p.x-c.x,dz=p.z-c.z;if(Math.abs(dx)>c.R+r+.1||Math.abs(dz)>c.R+r+.1)continue;
    if(!c.box){const d=Math.hypot(dx,dz),m=c.r+r;if(d<m&&d>1e-4){p.x=c.x+dx/d*m;p.z=c.z+dz/d*m}}
    else{const cs=Math.cos(c.ry),sn=Math.sin(c.ry),lx=dx*cs-dz*sn,lz=dx*sn+dz*cs,qx=clamp(lx,-c.w,c.w),qz=clamp(lz,-c.d,c.d);let ex=lx-qx,ez=lz-qz,d=Math.hypot(ex,ez);if(d>=r)continue;if(d<1e-4){const ax=c.w-Math.abs(lx),az=c.d-Math.abs(lz);if(ax<az){ex=Math.sign(lx)||1;ez=0;d=-ax}else{ex=0;ez=Math.sign(lz)||1;d=-az}}else{ex/=d;ez/=d}const k=r-d,wx=ex*cs+ez*sn,wz=-ex*sn+ez*cs;p.x+=wx*k;p.z+=wz*k}}
  for(const c of LOWCOL){if(y>=c.h-.12)continue;const dx=p.x-c.x,dz=p.z-c.z,d=Math.hypot(dx,dz),m=c.r+r;if(d<m&&d>1e-4){p.x=c.x+dx/d*m;p.z=c.z+dz/d*m}}
  for(const s of MUSH){const dx=p.x-s.x,dz=p.z-s.z,d=Math.hypot(dx,dz),m=.62*s.s+r;if(y<s.top-.35&&d<m&&d>1e-4){p.x=s.x+dx/d*m;p.z=s.z+dz/d*m}}}
const MUSH=[],LEAF=[];
function hitHouse(x,y,z){for(const c of COL){if(!c.box){if(c.r>1.5&&Math.hypot(x-c.x,z-c.z)<c.r+.5&&y<ground(c.x,c.z)+(c.r>3&&c.z<-40?17:c.r>2.5?3:5))return true;continue}if(c.w<1.5||c.d<1.5)continue;const dx=x-c.x,dz=z-c.z;if(Math.abs(dx)>6||Math.abs(dz)>6)continue;const cs=Math.cos(c.ry),sn=Math.sin(c.ry);if(Math.abs(dx*cs-dz*sn)<c.w+.75&&Math.abs(dx*sn+dz*cs)<c.d+.75&&y<ground(c.x,c.z)+5.6)return true}return false}
function tryMove(a,nx,nz,swimmer){const p={x:nx,z:nz};collide(p,.34*a.scale,a.y);const g=ground(p.x,p.z,a.y),d=Math.hypot(p.x-a.x,p.z-a.z);
  if(g<-.42&&!swimmer)return false;if(p.x<200&&Math.hypot(p.x,p.z)>73&&!isleNear(p.x,p.z))return false;if(g-a.y>.22+d*1.15&&g>a.y+.3)return false;a.x=p.x;a.z=p.z;return true}
function slide(a,dx,dz,sw){if(!tryMove(a,a.x+dx,a.z+dz,sw))if(!tryMove(a,a.x+dx,a.z,sw))tryMove(a,a.x,a.z+dz,sw)}
function fall(a,dt,sw){const g=ground(a.x,a.z,a.y),bird=a.k==='huhu';a.swim=!!(sw&&!bird&&g<-.62);a.hov=!!(sw&&bird&&g<-.25);const fl=a.swim?-.58:a.hov?.72+Math.sin(U.t.value*3.2)*.09:g;
  if(a.air){a.vy-=(a.glide&&a.vy<0?3:19)*dt;if(a.glide&&a.vy<-1.5)a.vy=-1.5;a.y+=a.vy*dt;
    for(const s of MUSH)if(a.vy<0&&a.y<s.top&&a.y>s.top-.7&&Math.hypot(a.x-s.x,a.z-s.z)<.95*s.s){a.vy=11.2;a.y=s.top;s.sq=.55;a.sq=1.3;sfx.boing();FX.puff(a.x,a.y,a.z,6);a.onB&&a.onB(s);return}
    if(a.y<=fl){a.y=fl;a.air=false;a.glide=false;a.sq=.78;if(a.vy<-3)(a.swim?sfx.splash:sfx.land)(),FX.puff(a.x,a.y,a.z,a.swim?0:7);a.vy=0}}
  else{if(fl<a.y-.45){a.air=true;a.vy=0}else a.y=a.y>fl?Math.max(fl,a.y-7*dt):Math.min(fl,a.y+9*dt)}}
/* ---------- 반짝이와 먼지 ---------- */
const FX={L:[],g:new T.IcosahedronGeometry(1,1),sg:new T.SphereGeometry(1,8,6)};
{const N=260;FX.im=new T.InstancedMesh(FX.g,new T.MeshStandardMaterial({roughness:.5,emissive:'#fff',emissiveIntensity:0}),N);FX.im.instanceColor=new T.InstancedBufferAttribute(new Float32Array(N*3).fill(1),3);FX.im.frustumCulled=false;FX.im.castShadow=false;scene.add(FX.im);FX.N=N;
 const gm=new T.MeshBasicMaterial({color:'#ffe79a',transparent:true,depthWrite:false,blending:T.AdditiveBlending});FX.gm=new T.InstancedMesh(FX.sg,gm,N);FX.gm.instanceColor=new T.InstancedBufferAttribute(new Float32Array(N*3).fill(1),3);FX.gm.frustumCulled=false;scene.add(FX.gm)}
FX.add=(o)=>{if(FX.L.length<480&&!window.FFM)FX.L.push(o)};
FX.puff=(x,y,z,n=5,c='#f3e6c8')=>{for(let i=0;i<n;i++){const a=Math.random()*6.28;FX.add({x,y:y+.08,z,vx:Math.cos(a)*1.3,vy:.6+Math.random()*.5,vz:Math.sin(a)*1.3,g:1.2,l:.45,t:0,s:.055+Math.random()*.045,c:new T.Color(c),gr:1,dr:3})}};
FX.burst=(x,y,z,n=26,cs=['#ff5d6c','#ffd23f','#3ecfb2','#6f7bff','#ffffff'],v=5)=>{for(let i=0;i<n;i++){const a=Math.random()*6.28,b=Math.random()*1.2+.2;FX.add({x,y,z,vx:Math.cos(a)*v*Math.cos(b)*Math.random(),vy:v*Math.sin(b)*(.6+Math.random()*.6),vz:Math.sin(a)*v*Math.cos(b)*Math.random(),g:7,l:1.5+Math.random()*.6,t:0,s:.055+Math.random()*.04,c:new T.Color(cs[i%cs.length]),sp:1,dr:.8})}};
FX.glit=(x,y,z,n=8,c='#ffe08a',r=.5)=>{for(let i=0;i<n;i++)FX.add({x:x+(Math.random()-.5)*r*2,y:y+(Math.random()-.5)*r*2,z:z+(Math.random()-.5)*r*2,vx:0,vy:.35+Math.random()*.5,vz:0,g:0,l:.7+Math.random()*.6,t:0,s:.035+Math.random()*.035,c:new T.Color(c),add:1})};
FX.fire=(x,y,z,c)=>{const q=new T.Color(c).multiplyScalar(2.2);for(let i=0;i<46;i++){const a=i*2.399,b=Math.acos(1-2*(i+.5)/46),v=8.5;FX.add({x,y,z,vx:Math.sin(b)*Math.cos(a)*v,vy:Math.cos(b)*v,vz:Math.sin(b)*Math.sin(a)*v,g:2.2,l:1.5+Math.random()*.5,t:0,s:.17,c:q,add:1,dr:1.4})}};
const dm=new T.Object3D();
FX.tick=dt=>{let i=0,j=0;for(let k=FX.L.length;k--;){const p=FX.L[k];p.t+=dt;if(p.t>p.l){FX.L[k]=FX.L[FX.L.length-1];FX.L.pop();continue}p.vy-=p.g*dt;const d=Math.exp(-(p.dr||0)*dt);p.vx*=d;p.vy*=p.g?1:d;p.vz*=d;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;const q=p.t/p.l,s=p.s*(p.gr?1+q*1.4:1)*(q>.6?(1-q)/.4:1)*(p.add?.7+.3*Math.sin(p.t*18+k):1);dm.position.set(p.x,p.y,p.z);dm.rotation.set(p.sp?p.t*7+k:0,p.sp?p.t*5:k,0);dm.scale.set(s,p.sp?s*.35:s,s*(p.sp?1.5:1));dm.updateMatrix();if(p.add){if(j<FX.N){FX.gm.setMatrixAt(j,dm.matrix);FX.gm.setColorAt(j++,p.c)}}else if(i<FX.N){FX.im.setMatrixAt(i,dm.matrix);FX.im.setColorAt(i++,p.c)}}
  FX.im.count=i;FX.gm.count=j;FX.im.instanceMatrix.needsUpdate=FX.gm.instanceMatrix.needsUpdate=true;FX.im.instanceColor.needsUpdate=FX.gm.instanceColor.needsUpdate=true};
/* 떠다니는 것: 낮엔 꽃잎, 밤엔 반딧불, 폭풍엔 비 */
const AIR=new T.Points(new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(new Float32Array(260*3),3)),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:U.t,pp:GRASS.uniforms.pp,md:{value:0},px:PXR},vertexShader:`uniform float t,md,px;uniform vec3 pp;varying float a;varying float id;void main(){float i=float(gl_VertexID);id=i;vec3 r=fract(vec3(i*.7549,i*.5698,i*.3819));vec3 D=vec3(26.,9.,26.);vec3 v=md>1.5?vec3(-5.,-22.,2.):md>.5?vec3(sin(t*.5+i)*.4,sin(t*.7+i*2.)*.3,cos(t*.4+i)*.4):vec3(-.9,-.35,.3);vec3 p=r*D+(md>1.5||md<.5?v*t:v*2.);if(md<.5)p.x+=sin(t*1.3+i)*.5;p=mod(p-pp,D)-D*.5;p.y=md>1.5?p.y+3.:p.y+2.6;vec4 m=viewMatrix*vec4(pp+p,1.);gl_Position=projectionMatrix*m;a=md>1.5?.5:md>.5?pow(.5+.5*sin(t*1.7+i*1.3),3.):.9;if(md<.5&&i>44.)a=0.;if(md>.5&&md<1.5&&i>70.)a=0.;gl_PointSize=px*(md>1.5?.16:md>.5?.13:.085)/-m.z;if(a<.01)gl_Position=vec4(9.);}`,
 fragmentShader:`uniform float md;varying float a,id;void main(){vec2 q=gl_PointCoord-.5;if(md>1.5){q.x+=q.y*.22;if(abs(q.x)>.03)discard;gl_FragColor=vec4(.75,.85,1.,.45);}else if(md>.5){float d=length(q);gl_FragColor=vec4(vec3(1.,.95,.45)*2.2,a*smoothstep(.5,.0,d));}else{float c=cos(id+1.),s=sin(id+1.);q=mat2(c,s,-s,c)*q;if(length(q*vec2(1.,1.9))>.45)discard;gl_FragColor=vec4(mix(vec3(1.,.55,.7),vec3(1.,.85,.9),fract(id*.37)),a);}
 #include <encodings_fragment>
 }`}));AIR.frustumCulled=false;scene.add(AIR);
/* ---------- 카메라 ---------- */
const CAM={yaw:Math.PI,pitch:.35,dist:8.9,mode:'follow',p:V3(0,8,20),l:V3(),p2:V3(),l2:V3(),k:4,shake:0,tp:V3()};
const camCut=(p,l,f)=>{CAM.mode='cut';CAM.p.set(...p);CAM.l.set(...l);CAM.p2.copy(CAM.p);CAM.l2.copy(CAM.l);CAM.fov=f||46};
const camGo=(p,l,k=2.2,f)=>{CAM.mode='cut';CAM.p2.set(...p);CAM.l2.set(...l);CAM.k=k;if(f)CAM.fov=f;if(calm||skip){CAM.p.copy(CAM.p2);CAM.l.copy(CAM.l2)}};
function camFollow(cut){CAM.mode='follow';CAM.fov=50;if(cut){CAM.snap=1}}
function camTick(dt,P){const f=CAM.fov||50;if(Math.abs(fovBase-f)>.05){fovBase=damp(fovBase,f,4,dt);setFov()}
  if(CAM.mode==='follow'&&P){if(IN.yaw||IN.pitch){CAM.yaw+=IN.yaw;CAM.pitch=clamp(CAM.pitch+IN.pitch,.08,.95);IN.yaw=IN.pitch=0}IN.drag=Math.max(0,IN.drag-dt);
    const psp=RIDE?Math.abs(RIDE.v):P.sp;if(psp>1&&!IN.drag){const d=angd(CAM.yaw,P.ry+Math.PI),s=Math.sin(d);CAM.yaw+=clamp(s*1.0,-.9,.9)*dt*(Math.abs(d)>2.6?.25:1)*Math.min(1,psp/4)}
    const port=cam.aspect<.9,D=CAM.dist*(port?1.22:1)*(CAM.far=damp(CAM.far||1,RIDE?1.42:1,2.5,dt)),h=1.0*P.scale+(port?.35:.25);CAM.tp.set(damp(CAM.tp.x,P.x,CAM.snap?999:11,dt),damp(CAM.tp.y,P.y,CAM.snap?999:6,dt),damp(CAM.tp.z,P.z,CAM.snap?999:11,dt));
    const l=V3(CAM.tp.x,CAM.tp.y+h,CAM.tp.z);let d=D*(CAM.sq||1);const cp=Math.cos(CAM.pitch),dir=V3(Math.sin(CAM.yaw)*cp,Math.sin(CAM.pitch),Math.cos(CAM.yaw)*cp);
    let hit=D;for(let i=3;i<11;i++){const q=i/10*D;if(hitHouse(l.x+dir.x*q,l.y+dir.y*q,l.z+dir.z*q)){hit=Math.max(2.4,q-.5);break}}CAM.sq=CAM.snap?hit/D:damp(CAM.sq||1,hit/D,hit/D<(CAM.sq||1)?16:3,dt);d=D*CAM.sq;const p=l.clone().addScaledVector(dir,d);const gh=Math.max(ground(p.x,p.z),0)+.5;if(p.y<gh)p.y=gh;
    if(CAM.snap){CAM.p.copy(p);CAM.l.copy(l);CAM.snap=0}else{const k=1-Math.exp(-14*dt);CAM.p.lerp(p,k);CAM.l.lerp(l,k)}}
  else{IN.yaw=IN.pitch=0;const k=1-Math.exp(-CAM.k*dt);CAM.p.lerp(CAM.p2,k);CAM.l.lerp(CAM.l2,k)}
  cam.position.copy(CAM.p);if(CAM.shake>0){CAM.shake=Math.max(0,CAM.shake-dt);const s=calm?0:CAM.shake*.25;cam.position.x+=Math.sin(U.t.value*61)*s;cam.position.y+=Math.sin(U.t.value*73)*s}cam.lookAt(CAM.l);
  {const sh=VH<540&&VW>VH,lw=!$('low').hidden,w=sh&&lw?($('pick').hidden?.17:.27):0;CAM.off=damp(CAM.off||0,w,6,dt);if(CAM.off>.004){cam.setViewOffset(VW,VH,0,CAM.off*VH,VW,VH)}else if(cam.view&&cam.view.enabled)cam.clearViewOffset();P3.uniforms.lo.value=CAM.off>.004?CAM.off:0}
  cam.updateMatrixWorld();if(CAM.mode==='follow'&&P){const v=V3(P.x,P.y+.8*P.scale,P.z),d=v.distanceTo(cam.position);v.project(cam);const pr=R.getPixelRatio();U.cut.value=d;U.ps.value.set((v.x*.5+.5)*VW*pr,(v.y*.5+.5)*VH*pr,Math.min(VW,VH)*.38*pr)}else if(speaker&&speaker.o.visible&&speaker.k!=='whale'&&!picking&&speaker!==N.dalsu){const v=V3(speaker.x,speaker.y+1*speaker.scale,speaker.z),d=v.distanceTo(cam.position);v.project(cam);const pr=R.getPixelRatio();U.cut.value=d+.2;U.ps.value.set((v.x*.5+.5)*VW*pr,(v.y*.5+.5)*VH*pr,Math.min(VW,VH)*.42*pr)}else U.cut.value=0}
function furLod(){for(const k in N){const n=N[k],f=n.fur;if(!f||!n.o.visible)continue;const d=Math.hypot(n.x-cam.position.x,n.y+.8-cam.position.y,n.z-cam.position.z)/Math.max(.6,n.scale);const hi=d<(Q.ratio>.75&&Q.bloom?7.2:4);f[0].visible=hi;f[1].visible=!hi&&d<(Q.bloom?17:8)}}
function cull(){furLod();envFor();pmx.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);frus.setFromProjectionMatrix(pmx);for(const i of INST){sphere.copy(i.sp);sphere.radius+=i.sp.radius<6?3:1;const d=(cam.position.distanceTo(i.sp.center)-i.sp.radius)/(SPY?SPY.k:1);i.m.visible=frus.intersectsSphere(sphere)&&d<i.far&&(i.lo?(i.lo===1)===(d>(Q.bloom?30:20)):true);i.m.castShadow=i.m.cs&&i.sp.center.distanceTo(sun.target.position)-i.sp.radius<SHR*1.25}}
function sunAt(x,y,z){if(SPY){x=SPY.t.x;z=SPY.t.z;y=Math.max(0,ground(x,z))}const s=SKY.uniforms.sd.value,k=SHR*2/2048;sun.target.position.set(Math.round(x/k)*k,y,Math.round(z/k)*k);sun.position.copy(sun.target.position).addScaledVector(s,42)}
