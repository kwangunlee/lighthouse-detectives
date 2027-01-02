from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[]
    for tag,W,H in(('a',390,780),('b',844,390)):
        pg=b.new_page(viewport={'width':W,'height':H},has_touch=True);serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
        pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
        def run(js,name=None):
            pg.evaluate("async()=>{const G=(x,z,o={})=>{GOALS=[{x,z,r:2,...o}];IA=[];GD.key=''};"+js+";IN.keys={};game.draw();}")
            if name:pg.wait_for_timeout(200);pg.screenshot(path=f'shots/{tag}{name}.png')
        run("game.auto(false);SAVE.voice=false;SAVE.ch=6;SAVE.cp={c:6,d:[]};SAVE.rq={mei:1,mole:1,peli:1,toto:1};SAVE.areas=AREAS.map(a=>a.k);SAVE.seen={swim:1,hov:1,swimk:1,hub:1,ride:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);for(let i=0;i<20;i++){await game.step(6)}G(25.4,-10.5);await game.step(30)",'g0')
        run("CAM.yaw+=2.6;await game.step(30)",'g1')
        run("game.tp(12,4);P.ry=1.57;CAM.yaw=-1.57;await game.step(30)",'g2')
        run("game.tp(-29,6);P.ry=3;CAM.yaw=0;G(-18,-23);await game.step(40)",'g3')
        run("game.tp(-2,50);CAM.yaw=Math.PI;G(ISLES[2].x,ISLES[2].z);await game.step(40)",'g4')
        if tag=='a':
            print(pg.evaluate("""async()=>{const out=[];game.tp(-.9,60);await game.step(6);ride();for(const I of[ISLES[2],ISLES[0],ISLES[1]]){GOALS=[{x:I.x,z:I.z,r:3}];GD.key='';let n=0;for(;n<2400;n++){if(Math.hypot(BOAT.x-I.x,BOAT.z-I.z)<I.r+8)break;const q=along(GD.b||measure([[P.x,P.z],[P.x,P.z]]),Math.max(0,GD.len-9)),a=Math.atan2(q[0]-P.x,q[1]-P.z);CAM.yaw=0;IN.jx=Math.sin(a);IN.jy=Math.cos(a);update(1/30)}out.push([I.n,n,(BOAT.x-I.x)|0,(BOAT.z-I.z)|0])}
              GOALS=[{x:-2,z:60,r:3}];GD.key='';let n=0;for(;n<2400;n++){if(Math.hypot(BOAT.x+2,BOAT.z-60)<9)break;const q=along(GD.b,Math.max(0,GD.len-9)),a=Math.atan2(q[0]-P.x,q[1]-P.z);CAM.yaw=0;IN.jx=Math.sin(a);IN.jy=Math.cos(a);update(1/30)}out.push(['부두로',n]);IN.jx=IN.jy=0;return out}"""))
        run("RIDE=null;body.classList.remove('ride');BOAT.x=1.05;BOAT.z=59;BOAT.ry=0;game.tp(-.9,60);await game.step(6);ride();GOALS=[{x:ISLES[2].x,z:ISLES[2].z,r:3}];GD.key='';CAM.yaw=Math.PI;for(let i=0;i<60;i++){const q=along(GD.b||measure([[P.x,P.z],[P.x,P.z+1]]),Math.max(0,GD.len-9)),a=Math.atan2(q[0]-P.x,q[1]-P.z)-CAM.yaw;IN.jx=Math.sin(a);IN.jy=Math.cos(a);await game.step(1)}IN.jx=IN.jy=0",'g5')
        pg.close()
    print('ERR',errs[:3]);b.close()
