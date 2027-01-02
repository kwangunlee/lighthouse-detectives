from pw import *
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':390,'height':780},has_touch=True);serve(pg);pg.on('pageerror',lambda e:print('E',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    def run(js,name):
        pg.evaluate("async()=>{"+js+";IN.keys={};game.draw();}");pg.wait_for_timeout(200);pg.screenshot(path=f'shots/{name}.png')
    run("game.auto(false);SAVE.voice=false;SAVE.ch=6;SAVE.cp={c:6,d:[]};SAVE.areas=AREAS.map(a=>a.k);SAVE.seen={swim:1,hov:1,swimk:1,hub:1,ride:1};game.play(6);for(let i=0;i<40;i++)await game.step(8);game.tp(N.mole.x+1.5,N.mole.z+1);await game.step(6);game.act();await game.step(6);for(let i=0;i<60&&game.film;i++){game.adv();await game.step(6)}await game.step(40)",'v0')
    run("game.tp(-2,40);P.ry=0;CAM.yaw=Math.PI;await game.step(40)",'v1')
    run("game.tp(-.9,60);await game.step(6);game.act();await game.step(4);for(let i=0;i<50;i++){const q=along(GD.b,Math.max(0,GD.len-9)),a=Math.atan2(q[0]-P.x,q[1]-P.z)-CAM.yaw;IN.jx=Math.sin(a);IN.jy=Math.cos(a);await game.step(1)}IN.jx=IN.jy=0",'v2')
    run("reset();game.play(3);for(let i=0;i<60;i++){await game.step(8);if(game.film)game.adv()}await game.step(30)",'v3');b.close()
