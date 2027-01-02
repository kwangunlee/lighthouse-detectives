// 등대마을 탐정단 - 그리기, 소리, 조작
const T=THREE;T.ColorManagement.legacyMode=false;
const $=i=>document.getElementById(i),clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,t)=>a+(b-a)*t,ease=t=>t*t*(3-2*t),V3=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const angd=(a,b)=>{let d=(b-a)%(Math.PI*2);if(d>Math.PI)d-=Math.PI*2;if(d<-Math.PI)d+=Math.PI*2;return d},damp=(a,b,k,dt)=>lerp(a,b,1-Math.exp(-k*dt));
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const U={t:{value:0},rim:{value:new T.Color('#ffffff')},cut:{value:0},ps:{value:new T.Vector3(0,0,1)}};
/* ---------- 모델 파일 읽기 ---------- */
function unpack(buf){
  const n=new DataView(buf).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,n))),b=4+n;
  return{h,get:(C,a)=>new C(buf.slice(b+a[0],b+a[0]+a[1]))}}
const LIN=new Uint16Array(256).map((_,i)=>{const c=i/255;return Math.round((c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4))*65535)});
function meshes(buf){const{h,get}=unpack(buf),out={};
  for(const k in h){const e=h[k],g=new T.BufferGeometry(),p=get(Uint16Array,e.p),P=new Float32Array(p.length);for(let i=0;i<p.length;i++)P[i]=p[i]/65535*e.sz+e.lo[i%3];
    g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(get(Int8Array,e.n),3,true));g.setIndex(new T.BufferAttribute(get(e.i32?Uint32Array:Uint16Array,e.i),1));
    if(e.uv)g.setAttribute('uv',new T.BufferAttribute(get(Uint16Array,e.uv),2,true));
    if(e.c){const c=get(Uint8Array,e.c),C=new Uint16Array(c.length);for(let i=0;i<c.length;i++)C[i]=LIN[c[i]];g.setAttribute('color',new T.BufferAttribute(C,3,true))}
    if(e.fl)g.setAttribute('fl',new T.BufferAttribute(get(Uint8Array,e.fl),1,true));
    if(e.j){g.setAttribute('skinIndex',new T.BufferAttribute(get(Uint8Array,e.j),4));g.setAttribute('skinWeight',new T.BufferAttribute(get(Uint8Array,e.w),4,true))}
    if(e.img)e.blob=new Blob([get(Uint8Array,e.img)],{type:'image/jpeg'});g.computeBoundingSphere();g.computeBoundingBox();out[k]={g,e}}return out}
async function texOf(blob,srgb=true){const im=await createImageBitmap(blob),t=new T.Texture(im);t.flipY=false;if(srgb)t.encoding=T.sRGBEncoding;t.anisotropy=4;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.needsUpdate=true;return t}
/* ---------- 화면 ---------- */
const R=new T.WebGLRenderer({canvas:$('cv'),antialias:true,powerPreference:'high-performance'});
R.outputEncoding=T.sRGBEncoding;R.toneMapping=T.ACESFilmicToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.info.autoReset=false;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(50,1,.15,420);
const sun=new T.DirectionalLight('#fff',2),hemi=new T.HemisphereLight('#fff','#888',.7);sun.castShadow=true;scene.add(sun,sun.target,hemi);scene.fog=new T.Fog('#cfe9f2',40,160);
const SHR=20;Object.assign(sun.shadow.camera,{left:-SHR,right:SHR,top:SHR,bottom:-SHR,near:1,far:90});sun.shadow.normalBias=.035;sun.shadow.bias=-.0004;sun.shadow.mapSize.set(2048,2048);
function patch(m,o={}){if(m.envMapIntensity!=null)m.envMapIntensity=o.env??.38;
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uT:U.t,rimC:U.rim,uCut:U.cut,uPS:U.ps});
    if(o.wind)s.vertexShader='uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      #ifdef USE_INSTANCING
      vec3 wp=vec3(instanceMatrix[3]);
      #else
      vec3 wp=vec3(modelMatrix[3]);
      #endif
      float wh=max(position.y-.5,0.);float sw=sin(uT*1.5+wp.x*.3+wp.z*.22)*.6+sin(uT*3.3+wp.x+position.y*1.4)*.25;transformed.x+=sw*wh*${o.wind.toFixed(3)};transformed.z+=cos(uT*1.2+wp.x*.4)*wh*${(o.wind*.6).toFixed(3)};`);
    s.fragmentShader='uniform vec3 rimC;uniform float uCut;uniform vec3 uPS;\n'+s.fragmentShader.replace('#include <output_fragment>',`float rf=pow(1.-clamp(dot(normalize(vViewPosition),normalize(vNormal)),0.,1.),3.2);outgoingLight+=rimC*rf*(diffuseColor.rgb*.8+.12)*${(o.rim??.5).toFixed(2)};
      #include <output_fragment>`);
    if(o.leaf){s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n{float fk=uv.x>.75&&uv.y>.5?0.:1.;transformed+=fk*.035*vec3(sin(uT*2.6+position.y*5.+position.x*7.),sin(uT*3.1+position.z*6.)*.6,cos(uT*2.3+position.x*6.));}');
      s.fragmentShader=s.fragmentShader.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;','float faceDirection = 1.0;').replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal=normalize(vNormal);').replace('#include <output_fragment>','{vec3 Ld=directionalLights[0].direction;float tr=pow(max(dot(normalize(vViewPosition),-Ld),0.),2.)*.55+.10;outgoingLight+=diffuseColor.rgb*vec3(1.05,1.1,.55)*directionalLights[0].color*tr*.30;}\n#include <output_fragment>')}
    if(o.det){s.uniforms.det={value:DET};s.vertexShader='varying vec3 vWp;varying vec3 vWn;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      vWp=position;vWn=normal;`);s.fragmentShader='uniform sampler2D det;varying vec3 vWp;varying vec3 vWn;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      {vec3 wn=pow(abs(vWn),vec3(4.));wn/=wn.x+wn.y+wn.z;vec3 q=vWp*.85;vec3 a=texture2D(det,q.zy).rgb*wn.x+texture2D(det,q.xz).rgb*wn.y+texture2D(det,q.xy).rgb*wn.z;vec3 b=texture2D(det,q.zy*3.7).rgb*wn.x+texture2D(det,q.xz*3.7).rgb*wn.y+texture2D(det,q.xy*3.7).rgb*wn.z;float br=clamp((diffuseColor.r-diffuseColor.b)*3.-.15,0.,1.);float k=mix(a.r*.6+b.r*.4,b.g,br*.6);diffuseColor.rgb*=.74+.52*k;}`)}
    if(o.see)s.fragmentShader=s.fragmentShader.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
      if(uCut>0.&&vViewPosition.z<uCut-1.1){float q=length((gl_FragCoord.xy-uPS.xy)/uPS.z);float th=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));if(smoothstep(1.,.5,q*${o.leaf?'.62':'1.'})>th)discard;if(smoothstep(${o.leaf?'7.5,4.6':'4.2,2.4'},vViewPosition.z)>th)discard;}`)};
  m.customProgramCacheKey=()=>'p'+(o.leaf||0)+(o.det||0)+(o.wind||0)+(o.rim??.5)+(o.see?1:0);return m}
/* 나뭇잎 그림: 직접 그린 잎, 꽃잎, 솔잎, 야자잎 */
const LEAFT=(()=>{const W=1024,H=1024,c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');let sd=11;const r=()=>(sd=(sd*16807)%2147483647)/2147483647,S=256,Hh=512;
  const tile=(t,f)=>{x.save();x.translate((t%4)*S,(t>>2)*Hh);x.beginPath();x.rect(3,3,S-6,Hh-6);x.clip();f();x.restore()};
  const leaf=(a,b,an,l,w,v)=>{x.save();x.translate(a,b);x.rotate(an);const g=x.createLinearGradient(0,-l,0,0);g.addColorStop(0,`hsl(0,0%,${v}%)`);g.addColorStop(1,`hsl(0,0%,${v*.72}%)`);x.fillStyle=g;x.beginPath();x.moveTo(0,0);x.bezierCurveTo(w,-l*.25,w*.9,-l*.75,0,-l);x.bezierCurveTo(-w*.9,-l*.75,-w,-l*.25,0,0);x.fill();x.strokeStyle=`hsla(0,0%,100%,.34)`;x.lineWidth=2.4;x.beginPath();x.moveTo(0,-2);x.lineTo(0,-l*.9);x.stroke();x.strokeStyle='hsla(0,0%,0%,.12)';x.lineWidth=1.6;for(let i=1;i<5;i++){const y=-l*i*.19;x.beginPath();x.moveTo(0,y);x.lineTo(w*.55,y-l*.12);x.moveTo(0,y);x.lineTo(-w*.55,y-l*.12);x.stroke()}x.restore()};
  tile(0,()=>{x.scale(1,2);for(let i=0;i<19;i++){const a=i*2.4,q=i<10?66:30;leaf(128+Math.cos(a)*q*.75,128+Math.sin(a)*q*.75,a+1.57+(r()-.5)*.7,58+r()*16,20+r()*6,78+i*1.15)}});
  tile(1,()=>{x.scale(1,2);for(let i=0;i<13;i++){const a=i*2.4,q=i<8?74:28,X=128+Math.cos(a)*q,Y=128+Math.sin(a)*q,R=27+r()*9,ro=r()*6;for(let k=0;k<5;k++){const b=ro+k*1.2566;x.fillStyle=`hsl(0,0%,${86+r()*12}%)`;x.beginPath();x.ellipse(X+Math.cos(b)*R*.52,Y+Math.sin(b)*R*.52,R*.54,R*.40,b,0,7);x.fill();x.strokeStyle='hsla(0,0%,55%,.22)';x.lineWidth=1.4;x.stroke()}x.fillStyle='hsl(0,0%,72%)';x.beginPath();x.arc(X,Y,R*.17,0,7);x.fill()}});
  tile(2,()=>{x.lineCap='round';x.strokeStyle='hsl(0,0%,52%)';x.lineWidth=9;x.beginPath();x.moveTo(128,508);x.lineTo(128,30);x.stroke();for(let i=0;i<150;i++){const t=i/150,y=496-t*470,s=i%2?1:-1,l=(118*(1-t*.74))*(.8+r()*.3);x.strokeStyle=`hsl(0,0%,${60+r()*38}%)`;x.lineWidth=6.5;x.beginPath();x.moveTo(128,y);x.quadraticCurveTo(128+s*l*.55,y-18,128+s*l,y-46-r()*16);x.stroke()}});
  tile(3,()=>{for(let i=0;i<46;i++){const t=i/46,y=500-t*480,l=122*Math.sin(Math.min(1,t*3.2+.25)*1.57)*(1-t*.55);for(const s of[1,-1]){x.fillStyle=`hsl(0,0%,${66+r()*26}%)`;x.beginPath();x.moveTo(128,y+8);x.quadraticCurveTo(128+s*l*.6,y-22,128+s*l,y-30-t*36);x.quadraticCurveTo(128+s*l*.5,y+2,128,y-7);x.fill()}}x.strokeStyle='hsl(0,0%,92%)';x.lineWidth=9;x.beginPath();x.moveTo(128,510);x.lineTo(128,24);x.stroke()});
  tile(4,()=>{x.scale(1,2);for(let k=0;k<6;k++){const b=k*1.047;x.fillStyle=`hsl(0,0%,${92+(k%2)*6}%)`;x.beginPath();x.ellipse(128+Math.cos(b)*58,128+Math.sin(b)*58,56,40,b,0,7);x.fill();x.strokeStyle='hsla(0,0%,50%,.25)';x.lineWidth=3;x.stroke()}x.fillStyle='hsl(45,95%,58%)';x.beginPath();x.arc(128,128,30,0,7);x.fill()});
  x.fillStyle='#fff';x.fillRect(3*S,Hh,S,Hh);const t=new T.CanvasTexture(c);t.flipY=false;t.encoding=T.sRGBEncoding;t.anisotropy=4;return t})();
/* 잔무늬: 나무결, 돌, 회벽에 아주 옅게 얹는다 */
const DET=(()=>{const n=256,c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d'),I=x.createImageData(n,n);const P=[8,16,32,64,128].map(f=>{const a=new Float32Array(f*f);for(let i=0;i<a.length;i++)a[i]=Math.random();return[f,a]});const s=(f,a,u,v)=>{const X=u*f,Y=v*f,i=X|0,j=Y|0,p=X-i,q=Y-j,g=(i,j)=>a[(j%f)*f+i%f],A=p*p*(3-2*p),B=q*q*(3-2*q);return(g(i,j)*(1-A)+g(i+1,j)*A)*(1-B)+(g(i,j+1)*(1-A)+g(i+1,j+1)*A)*B};
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const u=i/n,v=j/n;let w=0,am=.5;for(const[f,a]of P){w+=s(f,a,u,v)*am;am*=.62}w/=1.17;const gr=s(P[4][0],P[4][1],u,(v*.06)%1)*.6+s(P[3][0],P[3][1],u,(v*.1+.3)%1)*.4,k=(j*n+i)*4;I.data[k]=w*255;I.data[k+1]=gr*255;I.data[k+2]=s(P[3][0],P[3][1],u,v)*255;I.data[k+3]=255}x.putImageData(I,0,0);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;return t})();
const MAT={
  prop:patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.82}),{see:1,det:1}),
  item:patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.78}),{rim:.45,det:1}),
  leaf:patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.78,map:LEAFT,alphaTest:.42,side:T.DoubleSide}),{wind:.035,see:1,rim:.25,leaf:1}),
  flower:patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.8}),{wind:.12}),
  cloud:patch(new T.MeshStandardMaterial({vertexColors:true,roughness:1,emissive:'#8fa6c8',emissiveIntensity:.25,fog:false}),{rim:.6}),
  glass:new T.MeshStandardMaterial({color:'#9fd6ee',roughness:.12,metalness:.1,emissive:'#ffb84a',emissiveIntensity:0}),
  glow:new T.MeshStandardMaterial({color:'#fff3cf',roughness:.4,emissive:'#ffc862',emissiveIntensity:.15}),
  star:patch(new T.MeshStandardMaterial({color:'#ffe27a',roughness:.25,emissive:'#ffb81f',emissiveIntensity:.9}),{rim:1})};
/* 하늘 */
const SKY=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{a:{value:new T.Color()},b:{value:new T.Color()},c:{value:new T.Color()},sd:{value:V3(0,1,0)},sc:{value:new T.Color()},st:{value:0},t:U.t},
  vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}',
  fragmentShader:`varying vec3 d;uniform vec3 a,b,c,sd,sc;uniform float st,t;float h(vec3 p){return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5);}
  void main(){vec3 n=normalize(d);float y=n.y;vec3 k=mix(c,b,smoothstep(-.02,.22,y));k=mix(k,a,smoothstep(.15,.75,y));float s=max(dot(n,sd),0.);k+=sc*(pow(s,900.)*6.+pow(s,40.)*.35+pow(s,6.)*.18);
  if(st>0.&&y>0.){vec3 q=n*90.;vec3 f=floor(q);float r=h(f);if(r>.985){float z=length(fract(q)-.5);k+=vec3(1.,.95,.8)*smoothstep(.32,.0,z)*st*(.6+.4*sin(t*2.+r*900.));}}
  gl_FragColor=vec4(k,1.);
  #include <tonemapping_fragment>
  #include <encodings_fragment>
  }`});
const dome=new T.Mesh(new T.SphereGeometry(300,32,20),SKY);dome.frustumCulled=false;dome.renderOrder=-5;scene.add(dome);
/* 빛 번짐 후처리 */
const Q={level:2,bloom:true,ratio:1,auto:true};
const rtO={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false};
const RT={s:new T.WebGLRenderTarget(4,4,{...rtO,depthBuffer:true,samples:4}),a:new T.WebGLRenderTarget(4,4,rtO),b:new T.WebGLRenderTarget(4,4,rtO),c:new T.WebGLRenderTarget(4,4,rtO),d:new T.WebGLRenderTarget(4,4,rtO)};
const fsq=new T.Mesh(new T.PlaneGeometry(2,2)),fsc=new T.OrthographicCamera(-1,1,1,-1,0,1);fsq.frustumCulled=false;
const pass=(f,u)=>new T.ShaderMaterial({depthTest:false,depthWrite:false,toneMapped:false,uniforms:u,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:f});
const P1=pass('varying vec2 v;uniform sampler2D m;void main(){vec3 c=min(texture2D(m,v).rgb,vec3(6.));float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.15,2.6,l),1.);}',{m:{value:null}});
const P2=pass('varying vec2 v;uniform sampler2D m;uniform vec2 d;void main(){vec3 c=texture2D(m,v).rgb*.227;c+=(texture2D(m,v+d*1.385).rgb+texture2D(m,v-d*1.385).rgb)*.316;c+=(texture2D(m,v+d*3.23).rgb+texture2D(m,v-d*3.23).rgb)*.0703;gl_FragColor=vec4(c,1.);}',{m:{value:null},d:{value:new T.Vector2()}});
const P3=pass(`varying vec2 v;uniform sampler2D m,b1,b2;uniform float e,vg,lens,lo;uniform vec2 as;
 vec3 aces(vec3 x){const mat3 A=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x*=1./.6;x=A*x;vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.432951)+.238081;return clamp(B*(a/b),0.,1.);}
 void main(){vec2 q=v;float z=length((v-.5)*as);vec3 c=texture2D(m,q).rgb+texture2D(b1,q).rgb*.42+texture2D(b2,q).rgb*.55;c=aces(c*e);float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.14);c*=1.-vg*smoothstep(.35,1.05,z);
 if(lens>0.){z=length((v-vec2(.5,.5+lo))*as);float r=.36;c*=1.-lens*.82*smoothstep(r,r+.015,z);c=mix(c,vec3(.95,.66,.12),lens*(smoothstep(r-.012,r,z)-smoothstep(r+.03,r+.042,z)));}
 c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c,1.);}`,{m:{value:null},b1:{value:null},b2:{value:null},e:{value:1},vg:{value:.28},lens:{value:0},lo:{value:0},as:{value:new T.Vector2(1,1)}});
const blit=(mt,to)=>{fsq.material=mt;R.setRenderTarget(to);R.render(fsq,fsc)};
let VW=1,VH=1;const FINE=matchMedia('(pointer:fine)').matches;
function size(){VW=innerWidth;VH=innerHeight;const pr=Math.min(devicePixelRatio||1,2)*Q.ratio;R.setPixelRatio(pr);R.setSize(VW,VH,false);cam.aspect=VW/VH;const w=Math.floor(VW*pr),h=Math.floor(VH*pr);RT.s.setSize(w,h);const k=4;for(const n of'ab')RT[n].setSize(w/k|0,h/k|0);for(const n of'cd')RT[n].setSize(w/k/3|0,h/k/3|0);P3.uniforms.as.value.set(VW>VH?VW/VH:1,VW>VH?1:VH/VW);setFov()}
let fovBase=46;const setFov=()=>{cam.fov=Math.max(fovBase,2*Math.atan(Math.tan(fovBase*.5/57.3)*.92/Math.min(cam.aspect,.92))*57.3*.86);cam.updateProjectionMatrix()};
let expo=1;
function draw(){R.info.reset();if(!Q.bloom){R.toneMappingExposure=expo;R.setRenderTarget(null);R.render(scene,cam);return}
  R.toneMappingExposure=1;R.toneMapping=T.NoToneMapping;R.setRenderTarget(RT.s);R.render(scene,cam);P1.uniforms.m.value=RT.s.texture;blit(P1,RT.a);
  const bl=(s,t)=>{P2.uniforms.m.value=s.texture;P2.uniforms.d.value.set(1/s.width,0);blit(P2,t);P2.uniforms.m.value=t.texture;P2.uniforms.d.value.set(0,1/s.height);blit(P2,s)};
  bl(RT.a,RT.b);P2.uniforms.m.value=RT.a.texture;P2.uniforms.d.value.set(1/RT.a.width,1/RT.a.height);blit(P2,RT.c);bl(RT.c,RT.d);bl(RT.c,RT.d);
  const u=P3.uniforms;u.m.value=RT.s.texture;u.b1.value=RT.a.texture;u.b2.value=RT.c.texture;u.e.value=expo;blit(P3,null);R.toneMapping=T.ACESFilmicToneMapping}
/* ---------- 소리 ---------- */
const SND={on:true,voice:true};let AC,master,mus,sfxB,noiseB;
function audio(){if(AC){AC.state!=='running'&&AC.resume();return AC}try{AC=new(window.AudioContext||webkitAudioContext)();const cp=AC.createDynamicsCompressor();master=AC.createGain();mus=AC.createGain();sfxB=AC.createGain();mus.gain.value=.34;sfxB.gain.value=.8;mus.connect(master);sfxB.connect(master);master.connect(cp);cp.connect(AC.destination);
  setTimeout(()=>wets('stroke'),900);setTimeout(()=>wets('splash'),1500);noiseB=AC.createBuffer(1,AC.sampleRate*2,AC.sampleRate);const d=noiseB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;waves()}catch(e){AC=null}return AC}
const on=()=>SND.on&&AC&&!window.FFM;
function tone(f,d=.25,ty='triangle',v=.25,w=0,f2=0,out){if(!on())return;const o=AC.createOscillator(),g=AC.createGain(),s=AC.currentTime+w;o.type=ty;o.frequency.setValueAtTime(f,s);if(f2)o.frequency.exponentialRampToValueAtTime(f2,s+d);g.gain.setValueAtTime(0,s);g.gain.linearRampToValueAtTime(v,s+.008);g.gain.exponentialRampToValueAtTime(.0008,s+d);o.connect(g);g.connect(out||sfxB);o.start(s);o.stop(s+d+.02)}
function hiss(d=.2,f=1200,v=.25,q=1,w=0,f2=0,out){if(!on())return;const n=AC.createBufferSource(),b=AC.createBiquadFilter(),g=AC.createGain(),s=AC.currentTime+w;n.buffer=noiseB;n.loop=true;b.type='bandpass';b.Q.value=q;b.frequency.setValueAtTime(f,s);if(f2)b.frequency.exponentialRampToValueAtTime(f2,s+d);g.gain.setValueAtTime(v,s);g.gain.exponentialRampToValueAtTime(.0008,s+d);n.connect(b);b.connect(g);g.connect(out||sfxB);n.start(s,Math.random());n.stop(s+d+.02)}
/* 물소리: 치익 하는 잡음 대신, 크고 작은 물방울이 보글보글 터지는 소리를 모아 만든다 */
const WET={};
function wet(d,n,lo,hi,nz,at,tail){const sr=AC.sampleRate,N=Math.floor(sr*d),b=AC.createBuffer(1,N,sr),o=b.getChannelData(0);
  for(let i=0;i<n;i++){const u=Math.random(),f=lo*Math.pow(hi/lo,Math.pow(Math.random(),1.35)),dm=f*.043+.0014*Math.pow(f,1.5),t0=at+Math.pow(u,1.9)*(d-at-.1),a=(.25+.75*Math.random())*Math.pow(lo/f,.45)*Math.pow(1-u,.6),up=dm*(.05+Math.random()*.13),L=Math.min(N,Math.floor((t0+6/dm)*sr));let ph=Math.random()*6.283;for(let j=Math.floor(t0*sr);j<L;j++){const t=j/sr-t0;ph+=6.2832*f*(1+up*t)/sr;o[j]+=Math.sin(ph)*Math.exp(-dm*.55*t)*Math.min(1,t*700)*a}}
  let l1=0,l2=0;for(let j=0;j<N;j++){const t=j/sr,e=(t<at?Math.pow(t/at,2):Math.exp(-(t-at)*tail)),k=.045+.05*e;l1+=(Math.random()*2-1-l1)*k;l2+=(l1-l2)*k;o[j]+=l2*nz*e*5}
  let m=0;for(const v of o)m=Math.max(m,Math.abs(v));const F=Math.floor(sr*.06);for(let j=0;j<N;j++)o[j]=o[j]/m*Math.min(1,(N-j)/F);return b}
const wets=k=>WET[k]||(WET[k]=k==='stroke'?[0,1,2,3].map(()=>wet(.75,22,260,980,.55,.14,7)):[0,1,2].map(()=>wet(1.05,64,220,1500,1.1,.035,5.5)));
function water(k,v=.3,r=1,w=0){if(!on())return;const S=wets(k),n=AC.createBufferSource(),g=AC.createGain();n.buffer=S[Math.floor(Math.random()*S.length)];n.playbackRate.value=r*(.92+Math.random()*.16);g.gain.value=v;n.connect(g);g.connect(sfxB);n.start(AC.currentTime+w)}
/* 배가 물살을 가르는 소리: 빠르기에 따라 잔잔하게 커진다 */
let WK=null;function wake(v){if(!AC||!SND.on){if(WK)WK.g.gain.value=0;return}if(!WK){if(v<=0)return;const n=AC.createBufferSource(),f=AC.createBiquadFilter(),g=AC.createGain();n.buffer=noiseB;n.loop=true;n.playbackRate.value=.6;f.type='lowpass';f.frequency.value=420;g.gain.value=0;n.connect(f);f.connect(g);g.connect(sfxB);n.start();WK={f,g}}WK.g.gain.setTargetAtTime(v*.20,AC.currentTime,.25);WK.f.frequency.setTargetAtTime(300+v*420,AC.currentTime,.3)}
const sfx={step:()=>hiss(.07,500+Math.random()*400,.10,1.2),stone:()=>hiss(.05,1500+Math.random()*500,.08,2),jump:()=>tone(330,.18,'sine',.25,0,640),land:()=>{hiss(.12,300,.25);tone(120,.1,'sine',.2,0,70)},boing:()=>{tone(180,.4,'sine',.4,0,720);tone(360,.3,'triangle',.12,.03,900)},
  pick:()=>[880,1318].forEach((f,i)=>tone(f,.25,'triangle',.22,i*.07)),ding:()=>[659,880,1175].forEach((f,i)=>tone(f,.4,'triangle',.22,i*.09)),nope:()=>{tone(260,.2,'triangle',.2);tone(208,.32,'triangle',.2,.14)},boom:(f=70)=>{tone(f*1.7,.5,'sine',.7,0,f*.7);hiss(.18,180,.5)},thunder:()=>{hiss(1.9,220,.9,.5,0,60);tone(60,1.4,'sine',.5,.05,32)},
  splash:()=>water('splash',.42),swim:()=>water('stroke',.34),whoosh:()=>hiss(.5,400,.3,1,0,1800),bell:()=>[523,1046,1568,2093].forEach((f,i)=>tone(f,2.2-i*.4,'sine',.26/(i+1))),star:()=>[784,988,1175,1568,1976,2349].forEach((f,i)=>tone(f,.7,'sine',.16,i*.08)),tap:()=>tone(620,.09,'triangle',.16),win:()=>[523,659,784,1047,784,1047,1319].forEach((f,i)=>{tone(f,.45,'triangle',.22,i*.13);tone(f/2,.4,'sine',.16,i*.13)}),
  whale:()=>{tone(210,1.7,'sine',.35,0,330);tone(330,1.5,'sine',.25,1.4,190)},whaleB:()=>{tone(620,.6,'sine',.22,0,880);tone(880,.7,'sine',.2,.5,560)},pop:()=>tone(500,.12,'sine',.25,0,1200),fire:()=>{hiss(.9,900,.4,.6,0,200);tone(160,.3,'sine',.4,0,50)}};
let waveG;function waves(){const n=AC.createBufferSource(),f=AC.createBiquadFilter();waveG=AC.createGain();n.buffer=noiseB;n.loop=true;f.type='lowpass';f.frequency.value=520;waveG.gain.value=0;n.connect(f);f.connect(waveG);waveG.connect(master);n.start()}
/* 음악: 직접 쓴 짧은 곡들. 숫자는 음계 계단, 0은 쉼 */
const SC={maj:[0,2,4,5,7,9,11],min:[0,2,3,5,7,8,10]};
const SONG={
 title:{bpm:84,k:60,s:'maj',ch:[1,5,6,4,1,5,4,4],m:'5.3.5.8.7.5.3.0.6.5.3.5.2.0.0.0.5.3.5.8.9.8.5.0.6.7.8.5.8.0.0.0.',pl:1,pad:1},
 day:{bpm:112,k:60,s:'maj',ch:[1,1,4,4,2,5,1,5],m:'1.35.3.15.3.0...6.46.4.14.6.0...4.24.6.45.7.5.2.8.5.3.5.8.0.0.0.',pl:1,hop:1},
 night:{bpm:74,k:57,s:'min',ch:[1,6,3,7,1,6,4,5],m:'5...3...1.2.3...5...8...7.5.0...3...5...4.3.2...4...3...2.0...',pl:1,pad:1},
 think:{bpm:96,k:57,s:'min',ch:[1,1,4,1,6,4,5,5],m:'1.0.3.0.5.0.3.0.1.0.3.0.5.6.5.0.4.0.6.0.8.0.6.0.5.0.4.0.5...0.0.',hop:1},
 storm:{bpm:120,k:50,s:'min',ch:[1,1,6,6,4,4,5,5],m:'1.1.3.1.5.1.3.1.6.6.5.6.3.1.0.0.4.4.6.4.8.4.6.4.5.5.7.5.9...0...',pad:1,hop:1},
 happy:{bpm:126,k:62,s:'maj',ch:[1,4,5,1,6,4,5,1],m:'5.5.6.5.8.7.5.0.6.6.8.6.9.8.6.0.5.5.9.8.7.5.3.0.4.6.8.9.8...0...',pl:1,hop:1},
 sea:{bpm:66,k:53,s:'maj',ch:[1,3,4,5,6,3,4,1],m:'5...8...9.8.5...6...8...5...0...3...5...8.7.5...4...3...1...0...',pad:1,pl:1}};
let song=null,sbeat=0,snext=0;
const deg=(S,d)=>{d-=1;const s=SC[S.s];return S.k+12*Math.floor(d/7)+s[((d%7)+7)%7]},hz=m=>440*Math.pow(2,(m-69)/12);
function music(n){if(song===n)return;song=n;sbeat=0;snext=0}
function musicTick(){if(!on()||!song||document.hidden)return;const S=SONG[song],st=60/S.bpm/2,t=AC.currentTime;if(snext<t-.5)snext=t+.06;
  while(snext<t+.22){const w=snext-t,b=sbeat%64,bar=b>>3,i=b&7,c=S.ch[bar],ni=S.m[b],n=ni>='1'&&ni<='9'?+ni:0;
    if(n){const f=hz(deg(S,n)+12);tone(f,st*2.6,'triangle',.20,w,0,mus);tone(f*2,st*1.4,'sine',.05,w,0,mus)}
    if(S.pl&&i%2===0){const a=[c,c+2,c+4,c+7][(i/2)%4];tone(hz(deg(S,a)),st*2.2,'sine',.13,w,0,mus)}
    if(S.hop){if(i%4===0)tone(hz(deg(S,c)-12),st*1.8,'triangle',.24,w,0,mus);if(i%4===2)[c,c+2,c+4].forEach(a=>tone(hz(deg(S,a)),st*.8,'triangle',.07,w,0,mus));hiss(.035,i%4===2?5200:7500,i%2?.03:.05,1,w,0,mus)}
    else if(i===0)tone(hz(deg(S,c)-12),st*7,'sine',.24,w,0,mus);
    if(S.pad&&i===0)[c,c+2,c+4].forEach(a=>{const o=AC.createOscillator(),g=AC.createGain(),l=AC.createBiquadFilter();o.type='sawtooth';o.frequency.value=hz(deg(S,a));l.type='lowpass';l.frequency.value=620;const s=t+w;g.gain.setValueAtTime(0,s);g.gain.linearRampToValueAtTime(.045,s+st*2);g.gain.linearRampToValueAtTime(0,s+st*8.6);o.connect(l);l.connect(g);g.connect(mus);o.start(s);o.stop(s+st*8.8)});
    snext+=st;sbeat++}}
/* 목소리 */
/* 미리 녹음한 목소리: 장마다 한 묶음. 없는 대사만 기기 음성으로 읽는다 */
const VO={m:{},st:{},src:null,an:null,lv:0,miss:[]};
VO.load=c=>{if(c<0||c>7||VO.st[c])return VO.st[c];return VO.st[c]=fetch('voice'+c+'.bin'+(window.VER?'?v='+VER:'')).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>{const n=new DataView(b).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n)));for(const k in h)VO.m[k]={b,o:4+n+h[k][0],l:h[k][1],d:h[k][2]}}).catch(()=>{VO.st[c]=null})};
VO.stop=()=>{VO.tk=(VO.tk||0)+1;if(VO.src){const s=VO.src;VO.src=null;s.onended=null;try{s.stop()}catch(e){}}VO.duck(1)};
VO.duck=v=>{if(mus)mus.gain.setTargetAtTime(.34*v,AC.currentTime,.12)};
VO.level=()=>{if(!VO.src||!VO.an)return VO.lv=0;const a=VO.buf||(VO.buf=new Uint8Array(256));VO.an.getByteTimeDomainData(a);let s=0;for(let i=0;i<256;i++){const q=(a[i]-128)/128;s+=q*q}return VO.lv=Math.min(1,Math.sqrt(s/256)*5.5)};
VO.play=(k,start,end)=>{const c=VO.m[k];if(!c||!AC)return false;if(AC.state!=='running'){AC.resume().catch(()=>{});if(AC.state!=='running')return false}const t=VO.tk=(VO.tk||0)+1;AC.decodeAudioData(c.b.slice(c.o,c.o+c.l)).then(q=>{if(t!==VO.tk)return;const s=AC.createBufferSource(),g=AC.createGain();if(!VO.an){VO.an=AC.createAnalyser();VO.an.fftSize=256;VO.an.smoothingTimeConstant=.3;VO.an.connect(master)}g.gain.value=1.25;s.buffer=q;s.connect(g);g.connect(VO.an);s.onended=()=>{if(VO.src===s){VO.src=null;VO.duck(1);end&&end(true)}};VO.src=s;VO.duck(.42);s.start();start&&start()}).catch(()=>{if(t===VO.tk&&end)end(false)});return true};
const SS=window.speechSynthesis;let utt;const hush=()=>{try{VO.stop();SS&&SS.cancel()}catch(e){}};
function voice(text,pitch,start,end,k){if(!SND.on||!SND.voice)return false;if(k){if(VO.play(k+'|'+text,start,end))return true;if(!VO.m[k+'|'+text])VO.miss.push(k+'|'+text)}if(!SS)return false;try{const L=SS.getVoices(),v=L.find(v=>/^ko/i.test(v.lang)&&/natural|premium|enhanced|yuna|유나/i.test(v.name))||L.find(v=>/^ko/i.test(v.lang));if(L.length&&!v)return false;utt=new SpeechSynthesisUtterance(text);utt.lang='ko-KR';if(v)utt.voice=v;utt.rate=.98;utt.pitch=pitch;utt.onstart=start;utt.onend=()=>end&&end(true);utt.onerror=()=>end&&end(false);SS.speak(utt);return true}catch(e){return false}}
/* ---------- 조작 ---------- */
const IN={x:0,y:0,jump:false,jumpHeld:false,act:false,keys:{},yaw:0,pitch:0,drag:0};
let onTap=null,onDrag=null;const joy=$('joy'),knob=$('knob');let jp=null,cp=null;
const cv=$('cv');
cv.addEventListener('pointerdown',e=>{audio();try{cv.setPointerCapture(e.pointerId)}catch(_){}const x=e.clientX,y=e.clientY;if(onDrag&&onDrag('down',x,y)){cp={id:e.pointerId,x,y,sx:x,sy:y,grab:true};return}
  if(!jp&&IN.stick&&e.pointerType!=='mouse'&&x<VW*.5&&y>VH*.38){jp={id:e.pointerId,x,y,sx:x,sy:y,m:0};joy.style.left=x+'px';joy.style.top=y+'px';joy.classList.add('on')}else if(!cp)cp={id:e.pointerId,x,y,sx:x,sy:y,m:0}});
cv.addEventListener('pointermove',e=>{const x=e.clientX,y=e.clientY;if(jp&&e.pointerId===jp.id){let dx=x-jp.x,dy=y-jp.y,l=Math.hypot(dx,dy),r=52;jp.m=Math.max(jp.m,l);if(l>r){dx*=r/l;dy*=r/l}knob.style.transform=`translate(${dx}px,${dy}px)`;const d=Math.min(l,r)/r;if(d<.16){IN.jx=IN.jy=0}else{IN.jx=dx/r;IN.jy=dy/r}}
  else if(cp&&e.pointerId===cp.id){const dx=x-cp.sx,dy=y-cp.sy;cp.sx=x;cp.sy=y;cp.m=Math.max(cp.m||0,Math.hypot(x-cp.x,y-cp.y));if(onDrag&&onDrag('move',x,y,dx,dy))return;IN.yaw-=dx*.0062;IN.pitch+=dy*.004;IN.drag=1.6}});
const up=e=>{if(jp&&e.pointerId===jp.id){const t=jp.m<10;const q=jp;jp=null;IN.jx=IN.jy=0;knob.style.transform='';joy.classList.remove('on');joy.style.left=joy.style.top='';if(t&&onTap)onTap(q.x,q.y)}
  else if(cp&&e.pointerId===cp.id){const q=cp;cp=null;if(onDrag&&onDrag('up',e.clientX,e.clientY))return;if((q.m||0)<12&&onTap)onTap(q.x,q.y)}};
cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
const KM={ArrowUp:'u',KeyW:'u',ArrowDown:'d',KeyS:'d',ArrowLeft:'l',KeyA:'l',ArrowRight:'r',KeyD:'r'};
addEventListener('keydown',e=>{if(e.target.closest&&e.target.closest('input,button:focus-visible')&&(e.code==='Space'||e.code==='Enter'))return;audio();const k=KM[e.code];if(k){IN.keys[k]=1;e.preventDefault()}if(e.code==='Space'){if(!e.repeat){IN.jump=true;IN.adv=true}IN.jumpHeld=true;e.preventDefault()}if((e.code==='KeyE'||e.code==='Enter'||e.code==='KeyX')&&!e.repeat){IN.act=true;IN.adv=true}if(e.code==='Escape'&&window.onEsc)onEsc()});
addEventListener('keyup',e=>{const k=KM[e.code];if(k)IN.keys[k]=0;if(e.code==='Space')IN.jumpHeld=false});addEventListener('blur',()=>{IN.keys={};IN.jumpHeld=false});
function axis(){const k=IN.keys;let x=(IN.jx||0)+(k.r||0)-(k.l||0),y=(IN.jy||0)+(k.d||0)-(k.u||0);const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}return[x,y]}
/* 화면을 껐다 켜도 소리가 돌아온다 */
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&AC&&AC.state!=='running')AC.resume().catch(()=>{})});
