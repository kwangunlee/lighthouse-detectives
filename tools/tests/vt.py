from pw import *
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--no-sandbox','--autoplay-policy=no-user-gesture-required']);pg=b.new_page(viewport={'width':300,'height':560});serve(pg);E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000);pg.click('#bset');pg.click('#card [data-a=x]')
    print(pg.evaluate('''async()=>{audio();for(let c=0;c<7;c++)await VO.load(c);const o=[];let bad=0,mx=0;for(const k in VO.m){const c=VO.m[k];try{const q=await AC.decodeAudioData(c.b.slice(c.o,c.o+c.l));if(Math.abs(q.duration-c.d)>.25)bad++}catch(e){bad++}}
     const r=await new Promise(r=>{game.auto(false);let s=0;VO.play('bori|네! 별 조각은 제가 꼭 찾을게요!',()=>{s=performance.now();const t=setInterval(()=>{VO.level();mx=Math.max(mx,VO.lv)},30);setTimeout(()=>clearInterval(t),2500)},ok=>r([ok,Math.round(performance.now()-s)]))});return JSON.stringify({sr:AC.sampleRate,n:Object.keys(VO.m).length,bad,r,mx,ac:AC.state})}'''),E);b.close()
