# 화살표만 따라 걸어서 도착하는지: 여러 출발점 × 여러 목적지
from pw import *
import json
with sync_playwright() as p:
    b=launch(p);errs=[];pg=b.new_page(viewport={'width':390,'height':780});serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    r=pg.evaluate("""async()=>{game.auto(false);SAVE.voice=false;SAVE.ch=6;SAVE.cp={c:6,d:[]};SAVE.rq={mei:1,mole:1,peli:1,toto:1};SAVE.areas=AREAS.map(a=>a.k);SAVE.seen={swim:1,hov:1,swimk:1,hub:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);
      let t0=performance.now();guideInit();const ti=performance.now()-t0;t0=performance.now();for(let i=0;i<5;i++)field(GD.land,25,-15,2);const tf=(performance.now()-t0)/5;t0=performance.now();field(GD.sea,88,-78,2);const ts=performance.now()-t0;
      const pts=[[0,8,'광장'],[25.4,-10.5,'메이'],[-18,-23,'두리'],[-4.3,45,'펠리'],[6.6,-38,'등대'],[42,15,'동굴'],[-29,2,'집거리'],[8,34.5,'모자가게'],[-27.8,-31,'버섯숲'],[7.9,-7,'사무소'],[33,-20,'꽃밭'],[-2,63,'부두 끝'],[13,-4,'별 지도'],[25,10.2,'강가'],[-40,10,'서쪽'],[30,30,'남동']];const out=[];let ok=0;
      for(const A of pts)for(const B of pts){if(A===B)continue;const G={x:B[0],z:B[1],r:2};game.tp(A[0],A[1]);P.ry=Math.random()*6;GOALS=[G];IA=[];GD.key='';await game.step(1);const d0=Math.hypot(A[0]-B[0],A[1]-B[1]),L0=GD.len;let n=0,best=1e9,st=0,wet=0;for(;n<1400;n++){const d=Math.hypot(P.x-B[0],P.z-B[1]);if(d<2.4)break;if(GD.len<best-.2){best=GD.len;st=0}else if(++st>90)break;if(P.swim)wet++;const q=along(GD.b,Math.max(0,GD.b.len-1.7)),a=Math.atan2(q[0]-P.x,q[1]-P.z);CAM.yaw=0;IN.jx=Math.sin(a);IN.jy=Math.cos(a);update(1/30)}IN.jx=IN.jy=0;if(st>90||n>=1400)out.push([A[2],B[2],+P.x.toFixed(1),+P.z.toFixed(1),+GD.len.toFixed(1)]);else{ok++;if(wet>20)out.push(['헤엄',A[2],B[2],wet])}}
      return{준비:ti|0,길찾기:+tf.toFixed(1),바닷길:+ts.toFixed(1),ok,total:pts.length*(pts.length-1),out}}""")
    print(json.dumps(r,ensure_ascii=False));print('ERR',errs[:3]);b.close()
