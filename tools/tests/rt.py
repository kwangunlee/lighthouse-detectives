from pw import *
import time
with sync_playwright() as p:
    b=launch(p);c=b.new_context(viewport={'width':390,'height':780},has_touch=True,is_mobile=True,device_scale_factor=1);pg=c.new_page();serve(pg);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    t=time.time();pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000);print('load',round(time.time()-t,1))
    print('update ms',pg.evaluate('()=>{game.auto(false);const t=performance.now();for(let i=0;i<300;i++)update(1/60);const r=(performance.now()-t)/300;game.auto(true);return r.toFixed(2)}'))
    pg.wait_for_timeout(800);pg.tap('#bgo')
    for i in range(7):
        pg.wait_for_timeout(5000);print(i,pg.evaluate("()=>[NOW,$('who').textContent,$('txt').textContent,$('low').hidden,+U.t.value.toFixed(1),Q.ratio.toFixed(2),Q.bloom]"))
    # finish prologue by skip button
    for i in range(5):
        if pg.is_visible('#skip'):pg.tap('#skip')
        pg.wait_for_timeout(700)
    print(pg.evaluate("()=>[NOW,$('qt').textContent,ctl,$('sheet').hidden]"));pg.screenshot(path='shots/rt.png')
    # reload keeps progress
    pg.evaluate("()=>{SAVE.ch=3;save()}");pg.reload();pg.wait_for_function('window.ready',timeout=150000);print('resume',pg.inner_text('#bgo'),errs);b.close()
