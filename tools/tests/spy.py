from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[]
    for tag,W,H in(('a',390,780),):
        pg=b.new_page(viewport={'width':W,'height':H},has_touch=True);serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:400]))
        pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
        def run(js,name=None):
            r=pg.evaluate("async()=>{const st=async(n)=>{for(let i=0;i<n;i++){await game.step(2);await new Promise(r=>setTimeout(r,12))}};"+js+";IN.keys={};game.draw();}")
            if name:pg.wait_for_timeout(200);pg.screenshot(path=f'shots/{tag}{name}.png')
            return r
        run("game.auto(false);game.SAVE.voice=false;SAVE.ch=6;SAVE.stars=4;SAVE.cp={c:6,d:[]};SAVE.seen={swim:1,ride:1,hov:1,office:1,hub:1};SAVE.areas=AREAS.map(a=>a.k);SAVE.rq={mei:1,mole:1,peli:1,toto:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);game.tp(7.6,-5.8);await game.step(10);game.enter();await st(70)",'s0')
        run("for(let i=0;i<60;i++){IN.keys={u:1};await game.step(1);if(P.z<-2)break}IN.keys={};await st(20)",'s1');print(tag,pg.evaluate("()=>[document.getElementById('bact').textContent,P.x-300,P.z]"))
        run("P.x=300;P.z=-3.3;await game.step(6);game.act();await st(18)",'s2');run("await st(60)",'s3')
        # 야자나무 섬으로 돌리기
        aim="const aim=async(x,y,z)=>{for(let i=0;i<260;i++){const E=CAM.p,d=CAM.l.clone().sub(E),Y=Math.atan2(d.x,d.z),W=Math.atan2(x-E.x,z-E.z),Q=Math.atan2(d.y,Math.hypot(d.x,d.z)),V=Math.atan2(y-E.y,Math.hypot(x-E.x,z-E.z)),g=cam.fov/57.3/VH*1.05;game.drag('move',0,0,clamp(angd(Y,W)/g,-22,22),clamp((V-Q)/g,-22,22));await game.step(1)}};"
        run(aim+"await aim(ISLES[0].x+6,1.5,ISLES[0].z)",'s4');run(aim+"document.getElementById('spi').click();await st(20);await aim(ISLES[0].x,1.5,ISLES[0].z);await st(30)",'s5')
        run(aim+"document.getElementById('spi').click();await st(20);await aim(ISLES[2].x,2.5,ISLES[2].z);await st(30)",'s6')
        for q,k in enumerate(['mei','peli','dalsu','toto','mole']):
            run(aim+f"document.getElementById('spz').click();document.getElementById('spz').click();document.getElementById('spz').click();await st(16);await aim(N.{k}.x,N.{k}.y+.7,N.{k}.z);document.getElementById('spi').click();document.getElementById('spi').click();await st(16);await aim(N.{k}.x,N.{k}.y+.8,N.{k}.z);await st(40)",f'f{q}')
        run(aim+"document.getElementById('spz').click();document.getElementById('spz').click();await st(16);await aim(SAIL.x,3,SAIL.z);document.getElementById('spi').click();document.getElementById('spi').click();await st(16);await aim(SAIL.x,3,SAIL.z);await st(40)",'f5');run(aim+"document.getElementById('spz').click();await st(16);await aim(N.whaleM.x,1.2,N.whaleM.z);await st(40)",'f6');run(aim+"await aim(4,ground(4,-43)+8,-43);await st(40)",'f7');run(aim+"await aim(37.5,ground(37.5,-25)+5,-25);await st(40)",'f8');print(pg.evaluate("()=>[SAVE.spy,document.getElementById('spc').textContent]"))
        run("document.getElementById('spo').click();await st(70)",'s9');print('끝',pg.evaluate("()=>[INSIDE,ctl,!!SPY,document.body.className,document.getElementById('bact').textContent]"));pg.close()
    print('ERR',errs[:3]);b.close()
