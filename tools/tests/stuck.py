# 목소리를 켜고, 정답 대사 중에 대화창을 누르는 아이처럼 해 본다
import sys,pw,time
pw.ROOT=sys.argv[1]
from pw import *
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for mode in sys.argv[2:]:
        pg=b.new_page(viewport={'width':390,'height':700},has_touch=True);serve(pg);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000);pg.mouse.click(200,300)
        pg.evaluate("""async()=>{audio();game.auto(false);game.SAVE.voice=true;SND.voice=false;game.play(2);await VO.load(2);
          for(let i=0;i<900;i++){await game.step(8);const pk=document.getElementById('pick');if(!pk.hidden&&pk.children.length)break;if(game.film){game.adv();game.adv();continue}
            if(!document.getElementById('bact').hidden&&game.goals.length&&Math.hypot(game.P.x-game.goals[0][0],game.P.z-game.goals[0][1])<2.9){game.act();await game.step(2);continue}
            if(game.goals.length){const g=game.goals[0],P=game.P,d=Math.hypot(P.x-g[0],P.z-g[1]);if(d>1.7)game.tp(g[0]+(P.x-g[0])/d*1.6,g[1]+(P.z-g[1])/d*1.6)}}SND.voice=true}""")
        print(pg.evaluate("()=>[NOW,document.getElementById('txt').textContent,document.getElementById('qt').textContent,document.getElementById('pick').children.length,game.goals]"),flush=True)
        # 실제 시간으로 진행(그리기는 생략)
        pg.evaluate("""()=>{let t=performance.now();window.RT=setInterval(()=>{const n=performance.now(),d=Math.min(.05,(n-t)/1000);t=n;update(d)},30)}""")
        pg.evaluate("()=>document.querySelectorAll('#pick button')[1].click()");pg.wait_for_timeout(1500)
        if mode=='tap':pg.evaluate("()=>document.getElementById('say').click()")
        if mode=='suspend':pg.evaluate("()=>AC.suspend()")
        if mode=='canvas':pg.evaluate("()=>tapAt(200,200)")
        ok=None
        for i in range(24):
            pg.wait_for_timeout(1000)
            if pg.evaluate("()=>!!game.tap"):ok=i+1;break
        print(mode,'-> 깃발 놀이까지',f'{ok}초' if ok else '24초 지나도 멈춤',pg.evaluate("()=>[document.getElementById('txt').textContent.slice(0,24),AC.state]"),errs,flush=True);pg.close()
    b.close()
