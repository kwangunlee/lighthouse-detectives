from pw import *
with sync_playwright() as p:
    b=launch(p)
    for i,(W,H) in enumerate(((390,780),(844,390),(1280,720))):
        pg=b.new_page(viewport={'width':W,'height':H});serve(pg);pg.on('pageerror',lambda e:print('E',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=120000);pg.evaluate("async()=>{game.auto(false);SND.voice=false;await game.step(50);game.draw()}");pg.wait_for_timeout(300);pg.screenshot(path=f'shots/tt{i}.png')
        if i==0:
            pg.evaluate("async()=>{SAVE.ch=6;game.draw();document.getElementById('bch').click()}");pg.wait_for_timeout(300);pg.screenshot(path='shots/tt3.png')
        pg.close()
    b.close()
