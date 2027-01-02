from pw import *
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':390,'height':780});serve(pg);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]));pg.on('console',lambda m:errs.append(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    def run(js,name=None):
        r=pg.evaluate("async()=>{const walk=async(x,z,n=400)=>{for(let i=0;i<n;i++){const Q=game.P,d=Math.hypot(x-Q.x,z-Q.z);if(d<.6)return i;CAM.yaw=Math.atan2(Q.x-x,Q.z-z);IN.keys={u:1};await game.step(1)}IN.keys={};return -1};const talkOn=async()=>{for(let i=0;i<60&&game.film;i++){game.adv();await game.step(6)}await game.step(4)};const ride=async(x,z,R)=>{for(let i=0;i<1400;i++){CAM.yaw=Math.atan2(BOAT.x-x,BOAT.z-z);IN.keys={u:1};await game.step(1);if(landP&&Math.hypot(landP[0]-x,landP[1]-z)<R)break}IN.keys={};await game.step(8)};"+js+";IN.keys={};game.draw();}")
        if name:pg.screenshot(path=f'shots/{name}.png')
        return r
    run("game.auto(false);game.SAVE.voice=false;game.SAVE.ch=6;game.SAVE.stars=4;game.SAVE.cp={c:6,d:[]};SAVE.seen={swim:1,ride:1,hov:1,office:1};SAVE.areas=AREAS.map(a=>a.k);game.play(6);for(let i=0;i<14;i++)await game.step(8)",'w0')
    run("game.tp(8,54);await walk(14,66,120);CAM.yaw+=.7;await game.step(12)",'w1')
    run("game.tp(ISLES[1].x+2,ISLES[1].z+7);CAM.yaw=.3;await game.step(50)",'w2')
    # 부탁: 오리
    run("game.tp(N.mei.x,N.mei.z+1.6);await game.step(6);window.ZZ=[document.getElementById('bact').textContent];game.act();await game.step(6);await talkOn();ZZ.push(document.getElementById('qt').textContent,RQ&&RQ.k);game.draw()",'w3');print(pg.evaluate('()=>ZZ'))
    run("for(const[x,z]of[[-13.5,33.5],[12.5,-25],[-38.5,7.5]]){game.tp(x+1.5,z+.8);await game.step(8);game.act();await game.step(20)}ZZ=[document.getElementById('qt').textContent];await walk(-30,4,60)",'w4');print(pg.evaluate('()=>ZZ'))
    run("game.tp(N.mei.x+1,N.mei.z+2);await game.step(30);ZZ=[document.getElementById('bact').textContent];game.act();await game.step(6);await talkOn();ZZ.push(SAVE.rq,SAVE.bonus,RQ)");print(pg.evaluate('()=>ZZ'))
    # 보물
    run("game.tp(N.mole.x+1.5,N.mole.z+1);await game.step(6);game.act();await game.step(6);await talkOn();ZZ=[document.getElementById('qt').textContent];game.tp(-.9,60);await game.step(6);game.act();await game.step(4);await ride(XM.position.x,XM.position.z,9);game.act();await game.step(10);await walk(XM.position.x,XM.position.z+1.2,200);await game.step(4);ZZ.push(document.getElementById('bact').textContent);game.act();await game.step(75)",'w5');run("await game.step(36)",'w6');run("await talkOn();await game.step(8);ZZ.push(SAVE.hats,SAVE.bonus,SAVE.rq)");print(pg.evaluate('()=>ZZ'))
    run("game.tp(N.toto.x+1.4,N.toto.z+1);await game.step(6);ZZ=[document.getElementById('bact').textContent];game.act();await game.step(6);await talkOn();for(let i=0;i<20;i++){await game.step(4);await new Promise(r=>setTimeout(r,20))}ZZ.push(N.toto.x,N.toto.z);game.tp(N.toto.x+2,N.toto.z+2);await game.step(20)",'w7')
    run("for(let k=0;k<3;k++){game.tp(N.toto.x+1.2,N.toto.z+1.2);await game.step(6);game.act();await game.step(6);await talkOn();for(let i=0;i<24;i++){await game.step(4);await new Promise(r=>setTimeout(r,10))}}ZZ.push(SAVE.rq,SAVE.bonus)");print(pg.evaluate('()=>ZZ'))
    run("game.tp(N.peli.x+1.4,N.peli.z+1);await game.step(6);game.act();await game.step(6);await talkOn();game.tp(ISLES[2].x+1.5,ISLES[2].z+2);await game.step(8);ZZ=[document.getElementById('bact').textContent];game.act();await game.step(20)",'w8');run("await talkOn();await game.step(40);await talkOn();ZZ.push(SAVE.rq,SAVE.bonus)");print(pg.evaluate('()=>ZZ'))
    run("game.tp(7.6,-5.8);await game.step(4);game.enter();for(let i=0;i<24;i++)await game.step(4)",'w9')
    run("await walk(296.9,-1.9,200);await game.step(6)",'w10');run("await walk(303.0,-2.0,200);game.act();await game.step(4)",'w11')
    run("await walk(300.05,-2.0,200);game.act();for(let i=0;i<9;i++)await game.step(6)",'w12');run("for(let i=0;i<90;i++)await game.step(4);await walk(300,3.3,200);game.act();for(let i=0;i<20;i++)await game.step(4);document.getElementById('mapb').click()",'w13')
    print('ERR',errs[:6],pg.evaluate('()=>INSIDE'));b.close()
