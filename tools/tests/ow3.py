from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[]
    for tag,W,H in(('l',844,390),('d',1280,720)):
        pg=b.new_page(viewport={'width':W,'height':H},has_touch=(tag=='l'));serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)[:300]+(e.stack or '')[:300]))
        pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=90000)
        def run(js,name=None):
            pg.evaluate("async()=>{"+js+";IN.keys={};game.draw();}")
            if name:pg.screenshot(path=f'shots/{tag}{name}.png')
        run("game.auto(false);game.SAVE.voice=false;game.SAVE.ch=3;game.SAVE.stars=2;game.SAVE.cp={c:3,d:[]};game.play(6);for(let i=0;i<14;i++)await game.step(8)",'0')
        print(tag,'첫 안내',pg.evaluate("()=>[document.getElementById('qt').textContent,document.getElementById('cont').textContent,document.getElementById('cont').hidden]"))
        run("game.tp(-.9,60);await game.step(6);game.act();for(let i=0;i<60;i++){CAM.yaw=Math.atan2(BOAT.x-40,BOAT.z-90);IN.keys={u:1};await game.step(1)}",'1')
        run("RIDE=null;body.classList.remove('ride');game.tp(7.6,-5.8);await game.step(60);game.enter();for(let i=0;i<30;i++)await game.step(6)",'2')
        run("document.getElementById('mapb').click();game.leave();for(let i=0;i<30;i++)await game.step(6);document.getElementById('mapb').click();await game.step(3)",'3')
        # 저장하고 다시 열기
        run("SHUT&&0;",None) if False else None
        pg.evaluate("async()=>{document.querySelector('[data-a=x]').click();game.tp(-24,3);for(let i=0;i<10;i++)await game.step(8);savePos();}")
        print('자유 저장',pg.evaluate('()=>SAVE.free'));pg.reload();pg.wait_for_function('window.ready',timeout=90000);print(pg.evaluate("()=>document.getElementById('bgo').textContent"));pg.evaluate("async()=>{game.auto(false);SND.voice=false;document.getElementById('bgo').click();for(let i=0;i<30;i++){await game.step(6);await new Promise(r=>setTimeout(r,40))}}");print('다시',pg.evaluate('()=>[NOW,P.x,P.z]'));pg.evaluate('()=>game.draw()');pg.screenshot(path=f'shots/{tag}4.png')
        print('그리기',pg.evaluate("()=>{const r=REN.info;return [r.render.calls,r.render.triangles]}") if pg.evaluate("()=>typeof REN!=='undefined'") else '')
    print('ERR',errs[:4]);b.close()
