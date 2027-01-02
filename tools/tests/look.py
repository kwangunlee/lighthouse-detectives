# 인물 사진: look.py 이름 k1,k2.. [거리] [화면]  (앞, 비스듬히, 옆)
import sys
from pw import *
out,ks=sys.argv[1],sys.argv[2].split(',');D=float(sys.argv[3]) if len(sys.argv)>3 else 0
with sync_playwright() as p:
    b=launch(p);n=len(ks);pg=b.new_page(viewport={'width':min(1700,330*n),'height':430});serve(pg);pg.on('pageerror',lambda e:print('E',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    for i,(ry,act) in enumerate(((.0,''),(.65,'wave'),(1.57,''))):
        pg.evaluate("""async([ks,ry,act,D])=>{game.auto(false);game.SAVE.voice=false;document.querySelectorAll('#hud,#title,#low,.lb,#skip,#fade,#load,#mpause,#cont').forEach(e=>e.style.display='none');if(!window._l){window._l=1;reset();NOW=6;film(true);setTod('day');rain(0);cast({});}
          const n=ks.length,w=1.5;ks.forEach((k,i)=>{const a=N[k],x=(i-(n-1)/2)*w;a.scale=k==='whale'?.8:1;a.show(x,8.6,ry,1);a.y=ground(x,8.6);if(act)a.do(act,9)});const y=ground(0,8.6);const d=D||n*w*.5/Math.tan(.35)/Math.max(1,cam.aspect)*1.02;camCut([0,y+1.25,8.6+d],[0,y+.72,8.6],40);fovBase=40;setFov();await game.step(26);game.draw()}""",[ks,ry,act,D])
        pg.screenshot(path=f'shots/{out}{i}.png')
    b.close()
