from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[];pg=b.new_page(viewport={'width':390,'height':600});serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    def run(js,name=None):
        pg.evaluate("async()=>{"+js+";IN.keys={};game.draw();}")
        if name:pg.wait_for_timeout(250);pg.screenshot(path=f'shots/{name}.png')
    run("game.auto(false);game.SAVE.voice=false;SAVE.ch=6;SAVE.stars=4;SAVE.cp={c:6,d:[]};SAVE.seen={swim:1,ride:1,hov:1,office:1,hub:1,swimk:1};SAVE.areas=AREAS.map(a=>a.k);SAVE.rq={mei:1,mole:1,peli:1,toto:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);document.querySelectorAll('#hud').forEach(e=>e.style.visibility='hidden')")
    sw="game.tp(10,62);for(let i=0;i<30;i++){CAM.yaw=Math.atan2(P.x-16,P.z-70);IN.keys={u:1};await game.step(1)}"
    run(sw+"CAM.yaw=P.ry+.9;CAM.pitch=.16;camFollow(true);await game.step(3)",'m0')
    run("lead='kong';P=N.kong;"+sw+"CAM.yaw=P.ry-.8;CAM.pitch=.16;camFollow(true);await game.step(3)",'m1')
    run("lead='bori';P=N.bori;game.tp(-.9,60);await game.step(6);game.act();for(let i=0;i<30;i++){CAM.yaw=Math.atan2(BOAT.x+60,BOAT.z-85);IN.keys={u:1};await game.step(1)}film(true);camCut([BOAT.x+Math.sin(BOAT.ry+.7)*4.6,1.9,BOAT.z+Math.cos(BOAT.ry+.7)*4.6],[BOAT.x,.7,BOAT.z],44);RIDE=BOAT;await game.step(1)",'m2')
    run("RIDE=null;body.classList.remove('ride');reset();NOW=6;film(true);setTod('day',0);cast({});const C=(k,x,z,ry,a)=>{N[k].show(x,z,ry);if(a)N[k].do(a,99)};C('bori',0,9,0,'cheer');C('huhu',-1.3,8.8,.2,'think');C('kong',1.3,8.8,-.2,'sleep');camCut([0,1.3,16.5],[0,.75,9],34);fovBase=34;setFov();await game.step(20)",'m3')
    run("N.bori.do('look',99);N.huhu.do('wave',99);N.kong.do('wave',99);await game.step(20)",'m4')
    run("N.bori.do('sad',99);N.bori.mood='sad';N.huhu.do('drum',99);N.kong.act=null;const cc=new T.Mesh(PM.cake.g,MAT.prop);cc.scale.setScalar(.62);N.kong.b.body.add(cc);N.kong.carry=cc;await game.step(20)",'m5')
    run("N.bori.act=null;N.bori.mood='';for(const k of['bori','huhu','kong'])N[k].sp=6;N.kong.carry.visible=false;N.kong.carry=null;await game.step(13);for(const k of['bori','huhu','kong'])N[k].sp=6",'m6')
    run("for(const k of['bori','huhu','kong']){N[k].sp=0;N[k].hide()}N.toto.show(-1.1,9,.1);N.dalsu.show(0,9,0);N.mei.show(1.15,9,-.1);N.dalsu.talk=5;await game.step(6)",'m7')
    print('ERR',errs[:4]);b.close()
