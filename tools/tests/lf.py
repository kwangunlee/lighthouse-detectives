from pw import *
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':860,'height':400});serve(pg);pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    pg.evaluate("async()=>{game.auto(false);game.SAVE.voice=false;game.play(6);await game.step(100);film(true);gather()}")
    for i,f in enumerate([.45,.8,1.1,1.4]):
        pg.evaluate("async(f)=>{window.LF=f;near('huhu',{card:1,d:4.8});choose('huhu','바람이 아주 센 날에는 흔들리는 간판 가까이에 가지 않아요. 맞을까?',OX(true,'a','b'),true);await game.step(30);game.draw()}",f);pg.wait_for_timeout(500);pg.screenshot(path=f'shots/lf{i}.png');print(pg.evaluate('()=>[cam.fov,cam.position.toArray(),N.huhu.y]'))
    b.close()
