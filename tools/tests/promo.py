from pw import *
with sync_playwright() as p:
    b=launch(p)
    def page(W,H,d=1):
        pg=b.new_context(viewport={'width':W,'height':H},device_scale_factor=d).new_page();serve(pg);pg.on('pageerror',lambda e:print('E',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
        pg.evaluate("async()=>{game.auto(false);game.SAVE.voice=false;game.SAVE.ch=6;game.SAVE.stars=4;game.SAVE.shells=[...Array(17).keys()];await game.step(10)}");return pg
    hide="document.querySelectorAll('#hud,#title,#low,.lb,#skip,#fade,#load,#mpause,#cont').forEach(e=>e.style.visibility='hidden');"
    pg=page(1254,627,1)
    base="reset();NOW=6;film(true);setTod('sunset');star(true,.8);cast({});rain(0);SPEC.beam.rotation.y=-.55;SPINB=false;"
    pg.evaluate("async()=>{"+hide+base+"""N.bori.hat('rain');N.bori.show(-1.9,55.6,.05);N.huhu.show(-.75,54.9,-.15);N.kong.show(-3.05,54.9,.2);N.bori.scale=1;
      camCut([-3.0,1.65,60.0],[-3.35,1.9,52]);CAM.fov=36;fovBase=36;setFov();await game.step(20);N.bori.do('wave',9);N.huhu.do('cheer',9);N.kong.mood='happy';await game.step(26);game.draw()}""");pg.screenshot(path='shots/hero.png')
    pg.evaluate("async()=>{"+base.replace('sunset','day')+"""N.bori.show(1.2,8.1,.02);N.huhu.show(-.25,7.3,.2);N.kong.show(2.7,7.3,-.2);N.toto.show(4.4,5.6,-.4);N.mei.show(-2.1,5.9,.45);N.mei.hat('straw');N.whale.hide();N.duck1.show(.2,9.0,.3);N.duck2.show(2.4,9.1,-.3);
      camCut([1.4,1.9,13.2],[1.15,1.75,4]);CAM.fov=38;fovBase=38;setFov();await game.step(20);N.bori.do('wave',9);N.huhu.do('cheer',9);N.kong.do('cheer',9);N.toto.do('wave',9);N.mei.mood='happy';await game.step(25);FX.burst(1,5.2,6,70);await game.step(8);game.draw()}""");pg.screenshot(path='shots/cover.png')
    pg=page(960,540,1)
    pg.evaluate("async()=>{game.play(4);await game.step(140);document.querySelectorAll('.lb').forEach(e=>e.style.transition='none')}");
    pg.evaluate("async()=>{for(let i=0;i<8;i++){game.adv();game.adv();await game.step(8)}}");pg.wait_for_timeout(600)
    pg.evaluate("async()=>{game.tp(15.5,3.9);game.P.ry=1.5;CAM.yaw=1.5+Math.PI-.25;CAM.pitch=.27;camFollow(true);SAVE.stars=2;SHM.forEach(s=>s);SH();await game.step(4)}")
    pg.keyboard.down('w');pg.evaluate("async()=>await game.step(32)");pg.evaluate('()=>game.draw()');pg.wait_for_timeout(500);pg.screenshot(path='shots/playshot.png');pg.keyboard.up('w');b.close()
