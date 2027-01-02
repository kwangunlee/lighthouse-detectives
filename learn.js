/* 한자: 이야기에서 한 번 쓰고, 마을 표지판과 탐정 수첩에서 다시 만난다 */
document.documentElement.style.setProperty('--hzz','8');
const HZP=HANJA.PLAN,HZL=HANJA.LINE,HZK=Object.keys(HANJA.CH),HZCH={'프리퀄':0,'1장':1,'2장':2,'3장':3,'4장':4,'5장':5};
const hzOn=()=>SAVE.hz!==false,hk=k=>{SAVE.hk=SAVE.hk||{};return SAVE.hk[k]=SAVE.hk[k]||{w:0,q:0,s:0}},hkw=k=>((SAVE.hk||{})[k]||{}).w||0,hkName=k=>HANJA.CH[k][0]+' '+HANJA.CH[k][1],learned=q=>[...q.w].every(hkw);
const hzLog=()=>{HANJA.log={};for(const k in SAVE.hk||{})HANJA.log[k]=SAVE.hk[k].w};
/* 미리 녹음한 줄을 읽고, 다 읽으면 알려 준다 */
const hzSay=id=>new Promise(r=>{const L=HZL[id];if(!L)return setTimeout(r,300);hush();const c=VO.m[L[0]+'|'+L[1]];if(!voice(L[1],PITCH[L[0]]||1,null,()=>r(),L[0]))return setTimeout(r,1300);setTimeout(r,((c?c.d:2+L[1].length*.14)+.9)*1000)});
const HZS=[523,587,659,784,880,1047,1175,1319],hzSnd=(n,i=0)=>{if(n==='stroke')tone(HZS[i%8],.34,'triangle',.3);else if(n==='char')sfx.ding();else if(n==='word')sfx.win();else if(n==='miss')tone(230,.18,'sine',.2);else if(n==='tap')sfx.tap()};
const hzo=who=>({voice:hzSay,sound:hzSnd,face:pics[who]});
const wrote=w=>{for(const k of w)hk(k).w++;save()};
/* 이야기 속 한 자리. 이미 지나온 옛 저장에서는 다시 묻지 않는다 */
async function hanja(id){const c=CP();if(FF&&c&&!c.h&&FN<c.d.length){FQ++;return}
  return beat('hz'+id,()=>guard((async()=>{if(!hzOn())return;const q=HZP.find(q=>q.id===id),e=epoch;film(true);skip=false;hush();hideLow();hzLog();const r=await HANJA.story(id,hzo(q.who));if(e!==epoch||r.skipped)return;wrote(q.w);await memo(id)})()),null,()=>HANJA.cancel&&HANJA.cancel())}
/* 쓴 글자가 이야기 속 물건이 되어 보인다 */
async function memo(id){const g=k=>HANJA.glyph(k,'#1f3b52'),im=(k,s)=>`<img alt="" src="${pics[k]}" style="width:${s}px">`,st='<svg viewBox="0 0 24 24"><path d="M12 1.5l3.1 6.6 7.2.9-5.3 5 1.4 7.2L12 17.6l-6.4 3.6L7 14 1.7 9l7.2-.9z" fill="#fff" stroke="#cdb88f" stroke-width="1.6" stroke-dasharray="2.5 2" stroke-linejoin="round"/></svg>';
  const H={four:`<div class="p note1"><small>탐정 수첩</small><div class="g">${g('四')}</div><div class="s">${st.repeat(4)}</div></div>`,friend:`<div class="p flag1"><div class="g">${g('友')}</div><div class="f">${['bori','huhu','kong'].map(k=>im(k,58)).join('')}</div></div>`,house3:`<div class="p tag1">${im('cake',92)}<div class="g">${g('三')}</div><b>번 집</b></div>`,card:`<div class="p card1"><div class="g">${g('生')}${g('日')}</div>${im('cake',96)}<b>축하해요!</b></div>`}[id];if(!H)return;
  const e=$('hzm');e.innerHTML=H;e.hidden=false;sfx.pop();await wait(2.2);e.hidden=true}
/* ---------- 알아보기: 세 글자 가운데 고르기 ---------- */
const mix=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
function hzAsk(E,k,ok,no){const o=HZK.filter(c=>c!==k),L=mix([k,...mix(o.filter(hkw)).concat(mix(o.filter(c=>!hkw(c)))).slice(0,2)]);let miss=0;E.innerHTML='';return new Promise(done=>L.forEach(c=>{const b=document.createElement('button');b.dataset.g=c;b.innerHTML=HANJA.glyph(c)+'<span>?</span>';b.onclick=async e=>{e.stopPropagation();if(b.dataset.off||E.dataset.end)return;sfx.tap();b.dataset.off=1;b.lastChild.textContent=hkName(c);if(c===k){E.dataset.end=1;b.classList.add('yes');sfx.ding();const h=hk(k);if(!miss)h.q++;else h.m=(h.m||0)+1;save();await ok();delete E.dataset.end;done(miss)}else{miss++;sfx.nope();b.classList.add('no');no()}};E.append(b)}))}
async function hzPick(k){const E=$('pick');body.classList.add('talk');$('low').hidden=false;E.hidden=false;picking=true;E.className='hzp';quick('huhu',HZL['q:'+k][1]);await guard(hzAsk(E,k,async()=>{picking=false;N.huhu.o.visible&&N.huhu.do('cheer',1.5);await say('huhu',HZL.right[1])},()=>quick('huhu',HZL.wrong[1])));E.hidden=true;picking=false}
/* 이번 장에서 쓴 글자는 빼고, 가장 덜 익은 글자부터 */
const hzWeak=skip=>HZK.filter(k=>hkw(k)&&!(skip||'').includes(k)).sort((a,b)=>{const f=k=>hk(k).q-(hk(k).m||0)*.4;return f(a)-f(b)});
function hzQuiz(){const c=CP();if(FF&&c&&!c.h&&FN<c.d.length){FQ++;return}return beat('hzq',async()=>{if(!hzOn())return;const now=HZP.filter(q=>HZCH[q.ch]===NOW).map(q=>q.w).join(''),k=hzWeak(now)[0];if(k)await hzPick(k)})}
/* ---------- 마을 표지판 ---------- */
const SPOS={lamp:[3.9,10.2],four:[11.4,-2.2],up:[-27.6,-35.4],friend:[5.4,-3.0],house3:[-32.9,1.3],card:[-26.6,1.3],moon:[8.6,7.0],drum:[40.6,12.6],under:[22.6,-11.4],water:[-3.9,6.4],mom:[-3.2,61.2],light:[8.2,-38.4]};
let SG=null,MOON=null,MOONK=1,FLAG=null;
function signMesh(w){const g=new T.Group(),two=w.length>1,W=two?1.5:.94,H=.94,wd=new T.MeshStandardMaterial({color:'#8a5b3c',roughness:.9}),c=document.createElement('canvas');c.height=192;c.width=two?306:192;const x=c.getContext('2d');x.fillStyle='#fff3d6';x.fillRect(0,0,c.width,192);x.strokeStyle='#e0c48c';x.lineWidth=8;x.strokeRect(8,8,c.width-16,176);x.fillStyle='#1f3b52';[...w].forEach((k,i)=>{x.save();x.translate((two?12:0)+i*138+(two?0:12),two?30:12);const s=(two?138:168)/1024;x.scale(s,-s);x.translate(0,-900);for(const d of HANJA._data(k))x.fill(new Path2D(d));x.restore()});
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;const b=(w,h,d,x,y,z,m)=>{const q=new T.Mesh(new T.BoxGeometry(w,h,d),m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;g.add(q);return q};b(.13,.95,.13,0,.42,0,wd);b(W+.14,H+.14,.10,0,1.34,0,wd);b(W+.34,.13,.24,0,1.92,0,new T.MeshStandardMaterial({color:'#e2543f',roughness:.85}));const f=new T.Mesh(new T.PlaneGeometry(W,H),new T.MeshStandardMaterial({map:t,roughness:.9,emissive:'#ffffff',emissiveMap:t,emissiveIntensity:.12}));f.position.set(0,1.34,.056);f.receiveShadow=true;g.add(f);return g}
function learnInit(){hzLog();SG=HZP.map(q=>{const[x,z]=SPOS[q.id],m=signMesh(q.w);m.position.set(x,ground(x,z),z);m.visible=false;world.add(m);return{q,m,x,z,a:0,pop:0,cool:0,near:false,it:null}});
  MOON=new T.Mesh(new T.SphereGeometry(13,40,28),new T.MeshBasicMaterial({color:'#fff0b8',fog:false}));MOON.visible=false;scene.add(MOON);
  // 탐정단 깃발
  FLAG=new T.Group();const c=document.createElement('canvas');c.width=300;c.height=210;const x=c.getContext('2d');x.fillStyle='#ffc928';x.fillRect(0,0,300,210);x.fillStyle='#fff8e6';x.beginPath();x.arc(150,105,88,0,7);x.fill();x.fillStyle='#1f3b52';x.save();x.translate(75,30);x.scale(150/1024,-150/1024);x.translate(0,-900);for(const d of HANJA._data('友'))x.fill(new Path2D(d));x.restore();const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;const po=new T.Mesh(new T.CylinderGeometry(.05,.06,3.6,10),new T.MeshStandardMaterial({color:'#f5ead2',roughness:.8}));po.position.y=1.8;po.castShadow=true;const kn=new T.Mesh(new T.SphereGeometry(.11,14,10),new T.MeshStandardMaterial({color:'#e2543f',roughness:.6}));kn.position.y=3.64;const cl=new T.Mesh(new T.PlaneGeometry(1.6,1.12,12,1),new T.MeshStandardMaterial({map:t,side:T.DoubleSide,roughness:.9}));cl.position.set(.84,2.96,0);cl.castShadow=true;FLAG.add(po,kn,cl);FLAG.cl=cl;FLAG.k=0;const[fx,fz]=FPOS;FLAG.position.set(fx,ground(fx,fz),fz);FLAG.rotation.y=-.35;FLAG.visible=false;world.add(FLAG);
  $('sheet').addEventListener('click',hzSheet)}
const FPOS=[11.2,-6.9];
const canPlay=()=>NOW===6&&ctl&&!INSIDE&&!RIDE&&!RQ&&!HOLD;
function learnTick(dt,paused){if(!SG)return;const fm=body.classList.contains('film')||NOW<0,t=U.t.value;
  for(const s of SG){const vis=hzOn()&&!fm&&!INSIDE&&(learned(s.q)||SAVE.ch>HZCH[s.q.ch]);s.a=clamp(s.a+(vis?dt*2.6:-dt*6));s.m.visible=s.a>.01;if(!s.m.visible){drop(s);s.near=false;continue}
    const d=P?Math.hypot(P.x-s.x,P.z-s.z):99;s.pop=Math.max(0,s.pop-dt*1.6);s.cool-=dt;const e=ease(s.a);s.m.scale.set(1.12*e,1.12*e*(1+Math.sin(s.pop*9)*.10*s.pop),1.12*e);if(d<11)s.m.rotation.y+=angd(s.m.rotation.y,Math.atan2(P.x-s.x,P.z-s.z))*Math.min(1,dt*3);
    if(!ctl||paused||RIDE){drop(s);continue}
    if(d<2.5&&!s.near){s.near=true;s.pop=1;if(s.cool<0&&!speaker&&!VO.src&&$('tip').hidden){s.cool=40;const first=!seen('hzsign'),L=learned(s.q),two=s.q.w.length>1;if(first&&L){tip(HZL.sign[1],3.2);hzSay('sign')}else if(L){tip(two?HANJA.WORD[s.q.w][0]:hkName(s.q.w),2.4);hzSay(two?'w:'+s.q.w:'n:'+s.q.w)}}}else if(d>4.2)s.near=false;
    if(s.near&&canPlay()){if(!s.it)s.it={x:s.x,z:s.z,r:2.6,label:learned(s.q)?'글자 놀이':'글자 쓰기',fn:()=>signPlay(s)};if(!IA.includes(s.it))IA.push(s.it)}else drop(s)}
  if(FLAG){const on=hkw('友')>0&&hzOn();FLAG.visible=on;if(on){const p=FLAG.cl.geometry.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)+.8;p.setZ(i,Math.sin(x*3.4-t*5)*.10*x)}p.needsUpdate=true}}
  MOON.visible=tod.n==='night'&&!INSIDE&&MOONK>.01;if(MOON.visible)MOON.position.set(cam.position.x+163,cam.position.y+70*MOONK-26*(1-MOONK),cam.position.z-172)}
const drop=s=>{if(s.it){IA=IA.filter(i=>i!==s.it);s.it=null}};
/* 자유 놀이: 알아보고, 안 보고 혼자 써 본다. 하루에 한 번 조개를 받는다 */
async function signPlay(s){const q=s.q,qt=$('quest').hidden?'':$('qt').textContent,e=epoch;drop(s);film(true);skip=false;gather();near(lead,{card:1,d:4.6});hzLog();let n=0;
  if(!learned(q)){const r=await guard(HANJA.story(q.id,hzo(q.who)));if(!r.skipped){wrote(q.w);n=2;await memo(q.id)}}
  else{for(const k of new Set(q.w))if(!hk(k).q)await hzPick(k);hideLow();const r=await guard(HANJA.trace(q.w,{...hzo('huhu'),ask:HZL.solo[1],say:'solo',solo:true}));if(!r.skipped){for(const k of q.w){hk(k).w++;if(r.helped<=.5)hk(k).s++}const d=new Date().toDateString(),D=SAVE.hd=SAVE.hd||{};n=D[q.id]===d?0:D[q.id]?1:3;D[q.id]=d;save();P.do('cheer',2);FX.burst(P.x,P.y+2,P.z,36);await say('huhu',HZL[n?'solook':'solo2'][1],'cheer')}}
  if(e!==epoch)return;endTalk();if(qt)quest(qt);if(n)give(n);s.cool=40}
/* ---------- 한자 수첩 ---------- */
const STP=['따라 쓰기','알아보기','혼자 쓰기'],stamps=k=>{const h=(SAVE.hk||{})[k]||{};return[h.w>0,h.q>0,h.s>0]},stN=()=>HZK.reduce((n,k)=>n+stamps(k).filter(Boolean).length,0);
function hzBook(){const any=HZK.some(hkw);sheet(`<h2>한자 수첩</h2><p class="note">도장 ${stN()} / ${HZK.length*3}</p><div id="hzb">${HZK.map(k=>`<button data-hk="${k}" ${hkw(k)?'':'disabled'}>${hkw(k)?HANJA.glyph(k):HANJA.pic(k)}<b>${hkw(k)?hkName(k):'?'}</b><u>${stamps(k).map(v=>`<i class="${v?'on':''}"></i>`).join('')}</u></button>`).join('')}</div><p class="note hzl">${STP.map(s=>`<i class="on"></i>${s}`).join('')}</p><div class="list">${any?'<button class="btn big" data-a="hzq" style="background:var(--sun)">글자 알아맞히기</button>':'<p class="note">이야기에서 글자를 쓰면 여기에 모여요.</p>'}<button class="btn" data-a="x">닫기</button></div>`)}
async function hzSheet(e){const b=e.target.closest('button');if(!b||HANJA.open)return;const a=b.dataset.a;
  if(b.dataset.hk){const k=b.dataset.hk;hzLog();const r=await HANJA.trace(k,{...hzo('huhu'),ask:HZL.solo[1],say:'solo',solo:true,top:1});if(!r.skipped){hk(k).w++;if(r.helped<=.5)hk(k).s++;save()}if(!$('sheet').hidden)hzBook()}
  else if(a==='hzb')hzBook();else if(a==='hz'){SAVE.hz=!hzOn();save();settings()}
  else if(a==='hzq'){const L=hzWeak().slice(0,5);for(const k of L){sheet(`<h2>${hkName(k)}</h2><p class="note">어느 글자일까요?</p><div id="hzb" class="q"></div><div class="list"><button class="btn" data-a="hzb">그만하기</button></div>`);hzSay('q:'+k);const E=$('hzb');await hzAsk(E,k,()=>hzSay('right'),()=>hzSay('wrong'));if($('sheet').hidden||$('hzb')!==E)return}hzBook()}}
