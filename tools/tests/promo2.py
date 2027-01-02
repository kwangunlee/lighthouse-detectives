from pw import *
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':960,'height':540});serve(pg);pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    pg.evaluate("""async()=>{game.auto(false);game.SAVE.voice=false;SAVE.ch=6;SAVE.stars=4;SAVE.cp={c:6,d:[]};SAVE.shells=[...Array(17).keys()];SAVE.seen={ride:1,hub:1,swim:1,hov:1,office:1};SAVE.areas=AREAS.filter(a=>a.k!=='palm').map(a=>a.k);SAVE.rq={mei:1,mole:1,peli:1,toto:1};game.play(6);for(let i=0;i<24;i++)await game.step(8);
      BOAT.x=-71;BOAT.z=56;BOAT.ry=-1.25;game.tp(-69,57);ride();await game.step(2);CAM.pitch=.2;for(let i=0;i<42;i++){CAM.yaw=Math.atan2(BOAT.x+104,BOAT.z-44);IN.keys={u:1};await game.step(1)}document.getElementById('area').hidden=true;document.getElementById('tip').hidden=true;game.draw()}""")
    pg.wait_for_timeout(400);pg.screenshot(path='shots/playshot2.png');b.close()
