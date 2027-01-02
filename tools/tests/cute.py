from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[];pg=b.new_page(viewport={'width':390,'height':780});serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    def run(js,name=None):
        pg.evaluate("async()=>{"+js+";IN.keys={};game.draw();}")
        if name:pg.wait_for_timeout(250);pg.screenshot(path=f'shots/{name}.png')
    run("game.auto(false);game.SAVE.voice=false;await game.step(30)",'k0')
    run("SAVE.ch=6;SAVE.stars=4;SAVE.cp={c:6,d:[]};SAVE.seen={swim:1,ride:1,hov:1,office:1,hub:1};SAVE.areas=AREAS.map(a=>a.k);SAVE.rq={mei:1,mole:1,peli:1,toto:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);for(let i=0;i<26;i++){IN.keys={u:1};await game.step(1)}",'k1')
    run("CAM.yaw=P.ry;for(let i=0;i<30;i++){await game.step(1)}",'k2')
    for i,k in enumerate(['bori','huhu','kong','toto','mei','mole','peli','dalsu','crab']):
        run(f"film(true);N.{k}.mood='';near('{k}');N.{k}.talk=2;VO.src=null;await game.step(14)",f'p{i}')
    run("endTalk();film(false);game.tp(8,54);for(let i=0;i<60;i++){CAM.yaw=Math.atan2(P.x-14,P.z-70);IN.keys={u:1};await game.step(1)}",'k3')
    run("CAM.yaw=P.ry-.6;await game.step(20);for(let i=0;i<14;i++){IN.keys={};P.sp=3;await game.step(1)}",'k4')
    run("game.tp(-.9,60);await game.step(6);game.act();for(let i=0;i<50;i++){CAM.yaw=Math.atan2(BOAT.x+60,BOAT.z-85);IN.keys={u:1};await game.step(1)}CAM.yaw=BOAT.ry+.7;CAM.pitch=.2;await game.step(30)",'k5')
    run("RIDE=null;body.classList.remove('ride');game.tp(7.6,-5.8);await game.step(60);game.enter();for(let i=0;i<30;i++)await game.step(6)",'k6')
    for i,h in enumerate(['rain','crown','wreath','wizard','pirate','straw','capt']):
        run(("game.leave();for(let i=0;i<30;i++)await game.step(6);film(true);reset();NOW=6;film(true);cast({});" if i==0 else '')+f"setTod('day',0);team.forEach(k=>N[k].hat('{h}'));N.bori.hat('{h}');N.huhu.hat('{h}');N.kong.hat('{h}');N.bori.show(0,9,0);N.huhu.show(-1.2,8.6,.2);N.kong.show(1.2,8.6,-.2);const pt=1;camCut([0,1.5,15.5],[0,.85,9],34);fovBase=34;setFov();await game.step(20)",f'h{i}')
    print('ERR',errs[:4]);b.close()
