from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[];pg=b.new_page(viewport={'width':390,'height':780},has_touch=True);serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    def run(js,name=None):
        pg.evaluate("async()=>{const talkOn=async()=>{for(let i=0;i<60&&game.film;i++){game.adv();await game.step(6)}await game.step(4)};"+js+";IN.keys={};game.draw();}")
        if name:pg.screenshot(path=f'shots/{name}.png')
    run("game.auto(false);game.SAVE.voice=false;game.SAVE.ch=4;game.SAVE.stars=3;game.SAVE.cp={c:4,d:[]};SAVE.areas=AREAS.map(a=>a.k);SAVE.seen={swim:1,ride:1,hov:1,office:1,hub:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);game.tp(BPOS[0]+.5,BPOS[1]+2);CAM.yaw=Math.PI*.1;await game.step(20)",'z0')
    for i,k in []:
        run(f"game.tp(N.{k}.x+.8,N.{k}.z+1.6);await game.step(20)",f'z{1+i*2}');run("game.act();await game.step(30)",f'z{2+i*2}');run("await talkOn();RQ=null;GOALS=[];IA=[];hub();N.toto.show(43,15,-1);for(let i=0;i<20;i++){await game.step(5);await new Promise(r=>setTimeout(r,40))}")
    run("game.tp(7.6,-5.8);await game.step(4);game.enter();for(let i=0;i<24;i++)await game.step(4);P.x=297.2;P.z=-1.7;await game.step(6);game.act();for(let i=0;i<120;i++){await game.step(3);await new Promise(r=>setTimeout(r,8))}",'z9')
    run("game.leave();for(let i=0;i<30;i++){await game.step(4);await new Promise(r=>setTimeout(r,30))}",'z10');run("game.tp(-.9,60);await game.step(10);game.act();for(let i=0;i<120;i++){CAM.yaw=Math.atan2(BOAT.x-60,BOAT.z-80);IN.keys={u:1};await game.step(1)}",'z11')
    print('ERR',errs[:4]);b.close()
