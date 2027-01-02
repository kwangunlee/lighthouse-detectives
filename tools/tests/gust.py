from pw import *
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':390,'height':800},has_touch=True);serve(pg);pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    print(pg.evaluate("""async()=>{game.auto(false);game.SAVE.voice=false;game.play(0);for(let i=0;i<400&&!(ctl&&!game.film);i++){await game.step(10);if(game.gn&&document.querySelector('#pick.one button')&&!document.getElementById('pick').hidden){const g=game.gn;for(let k=0;k<g;k++){document.querySelector('#pick button').click();await game.step(3)}await game.step(60)}else game.adv()}
      const P=game.P,log=[];P.x=.3;P.z=8;await game.step(6);game.tp(3.0,7);await game.step(6);game.act();await game.step(6);log.push(['lit',BK!==null,document.getElementById('qt').textContent]);
      window.LG=log;return log}"""))
    pg.evaluate("async()=>{game.tp(4,-3);let z0=game.P.z;for(let i=0;i<30&&!/바람/.test(document.getElementById('tip').textContent);i++)await game.step(8);LG.push(['warn',document.getElementById('tip').textContent]);await game.step(44);z0=game.P.z;await game.step(12);game.draw()}");pg.screenshot(path='shots/g0.png')
    print(pg.evaluate("async()=>{const a=game.P.z;await game.step(40);LG.push(['pushed',a,game.P.z]);game.tp(3.2,3.6);const z=game.P.z;await game.step(220);LG.push(['safe',z,game.P.z]);return LG}"))
    # 계속 앞으로 걸을 때 도착하는지
    print(pg.evaluate("""async()=>{game.tp(3.2,2);CAM.yaw=0;let t=0;const k={};for(;t<900&&game.P.z>-11;t++){const P=game.P;IN.keys={};const a=CAM.yaw;const dx=4.6-P.x,dz=-12-P.z,w=Math.atan2(dx,dz);P.mx=Math.sin(w);P.mz=Math.cos(w);P.sp=6*.88;const s=1/30;slide(P,P.mx*P.sp*s,P.mz*P.sp*s,false);await game.step(1)}return ['도착까지(초)',t/30,game.P.z]}"""))
    b.close()
