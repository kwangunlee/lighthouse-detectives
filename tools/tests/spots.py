from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[];pg=b.new_page(viewport={'width':390,'height':780});serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
    print(pg.evaluate("""async()=>{game.auto(false);SAVE.voice=false;SAVE.ch=6;SAVE.cp={c:6,d:[]};SAVE.seen={office:1,hub:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);game.tp(7.6,-5.8);await game.step(6);game.enter();for(let i=0;i<50;i++){await game.step(3);await new Promise(r=>setTimeout(r,15))}
      const out=[];for(const[x,z]of[[3,2.5],[5.4,2.3],[5.4,-.9],[4.4,-3.6],[2,-3],[0,-3.4],[-3.2,-3],[-4.4,-2.9],[-3,1],[-5.5,2.6],[-3,3.5],[0,4.9]]){let n=0;for(;n<160;n++){const d=Math.hypot(x+300-P.x,z-P.z);if(d<.35)break;CAM.yaw=0;const a=Math.atan2(x+300-P.x,z-P.z);IN.keys={};IN.jx=Math.sin(a);IN.jy=Math.cos(a);await game.step(1)}IN.jx=IN.jy=0;await game.step(4);out.push([x,z,n<160?'도착':'막힘',document.getElementById('bact').hidden?'-':document.getElementById('bact').textContent])}
      game.leave();for(let i=0;i<50;i++){await game.step(3);await new Promise(r=>setTimeout(r,15))}out.push(['밖',INSIDE,team.map(k=>N[k].scale),P.x,P.z]);return out}"""));print('ERR',errs);b.close()
