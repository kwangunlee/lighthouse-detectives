from pw import *
import sys
JS={
'swim':"game.play(6);await go(30);game.tp(6,57);await game.step(4);for(let i=0;i<70;i++){IN.keys={d:1};CAM.yaw=Math.PI*.0;await game.step(1)}IN.keys={};",
}
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':390,'height':780});serve(pg);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]));pg.on('console',lambda m:errs.append(m.text[:500]) if m.type=='error' and 'ERR_' not in m.text else None)
    pg.goto('http://g.test/index.html');pg.wait_for_timeout(500)
    try:pg.wait_for_function('window.ready',timeout=90000)
    except Exception as e:print('NOT READY',errs[:4]);b.close();sys.exit()
    def run(js,name=None,draw=True):
        r=pg.evaluate("async()=>{const walk=async(x,z,n=400)=>{const P=game.P;for(let i=0;i<n;i++){const Q=game.P,d=Math.hypot(x-Q.x,z-Q.z);if(d<.6)return i;CAM.yaw=Math.atan2(Q.x-x,Q.z-z);IN.keys={u:1};await game.step(1)}IN.keys={};return -1};"+js+";IN.keys={};"+("game.draw();" if draw else "")+"}")
        if name:pg.screenshot(path=f'shots/{name}.png')
        return r
    run("game.auto(false);game.SAVE.voice=false;game.SAVE.ch=6;game.SAVE.stars=4;game.SAVE.cp={c:6,d:[]};game.play(6);for(let i=0;i<14;i++)await game.step(8)",'o0')
    # 헤엄: 부두 옆 바다
    print('헤엄',run("game.tp(8,52);await game.step(3);const n=await walk(10,64,300);await game.step(6);window.R1=[n,game.P.swim,N.huhu.hov,N.kong.swim,+game.P.y.toFixed(2)]",'o1') or pg.evaluate('()=>R1'))
    # 개천 건너기 여러 곳
    print('개천',pg.evaluate("""async()=>{const out=[];for(const k of['bori','huhu','kong'])for(const z of[-16,-8,12,20,32]){const rx=W.river?0:0;let c=18;/*강 가운데*/let mn=9;for(let x=8;x<32;x+=.25){const g=Hraw(x,z);if(g<mn){mn=g;c=x}}
       if(lead!==k){const a=N[k];lead=k;P=a}for(const s of[1,-1]){P.air=false;P.x=c-7*s;P.z=z;P.y=ground(P.x,P.z);trail=[];let ok=0;for(let i=0;i<260;i++){CAM.yaw=s>0?-Math.PI/2:Math.PI/2;IN.keys={u:1};CAM.yaw=Math.atan2(P.x-(c+7*s),P.z-z);await game.step(1);if((P.x-c)*s>6){ok=1;break}}IN.keys={};if(!ok)out.push([k,z,s,+(P.x-c).toFixed(1),+P.y.toFixed(1)])}}lead='bori';P=N.bori;return out.length?out:'모두 건넘'}"""))
    run("game.tp(12.5,16);await game.step(3);await walk(17.5,16,90)",'o2')
    print('배',run("game.tp(-.9,60);await game.step(6);window.R2=[document.getElementById('bact').textContent];game.act();await game.step(4);R2.push(!!RIDE);CAM.yaw=Math.PI*0;for(let i=0;i<110;i++){IN.keys={u:1};CAM.yaw=Math.atan2(BOAT.x-(-60),BOAT.z-85);await game.step(1)}",'o3') or pg.evaluate('()=>R2'))
    print('섬까지',run("window.R3=-1;for(let i=0;i<900;i++){const x=-104,z=46;CAM.yaw=Math.atan2(BOAT.x-x,BOAT.z-z);IN.keys={u:1};await game.step(1);if(landP&&Math.hypot(BOAT.x-x,BOAT.z-z)<20){R3=i;break}}IN.keys={};await game.step(10)",'o4') or pg.evaluate('()=>[R3,BOAT.x,BOAT.z,landP]'))
    run("game.act();await game.step(30)",'o5');print('내림',pg.evaluate("()=>[!!RIDE,P.x,P.z,P.y,SAVE.areas]"))
    run("game.tp(ISLES[1].x+2,ISLES[1].z+6);await game.step(20)",'o6');run("game.tp(ISLES[2].x+1,ISLES[2].z+4);await game.step(40)",'o7')
    run("game.tp(7.6,-5.8);await game.step(4);game.enter();for(let i=0;i<20;i++)await game.step(4)",'o8');print('사무소',pg.evaluate('()=>[INSIDE,P.x,P.z]'))
    run("const n=await walk(303.1,.1,160);window.R4=[n,document.getElementById('bact').textContent]",'o9');print(pg.evaluate('()=>R4'))
    print('ERR',errs[:6]);b.close()
