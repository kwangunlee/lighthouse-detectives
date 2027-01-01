import sys
from pw import *
with sync_playwright() as p:
    b=launch(p);errs=[];names=[]
    for W,H,t in((430,860,'P'),(900,420,'L'),(1280,760,'D')):
        pg=b.new_page(viewport={'width':W,'height':H});serve(pg);pg.on('pageerror',lambda e:errs.append(str(e)));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
        pg.evaluate('async()=>{game.auto(false);game.SAVE.voice=false;game.SAVE.ch=6;await game.step(30)}')
        def s(n):pg.evaluate('()=>game.draw()');pg.wait_for_timeout(350);pg.screenshot(path=f'shots/{t}{n}.png');names.append(f'{t}{n}')
        st=lambda n:pg.evaluate('async(n)=>await game.step(n)',n)
        s('title');pg.evaluate('()=>{game.play(6)}');st(150);pg.wait_for_timeout(500)
        pg.keyboard.down('w');st(50);s('run');pg.keyboard.up('w')
        pos=pg.evaluate('()=>[game.P.x,game.P.z]');print(t,'moved to',pos)
        if t=='P':
            # virtual joystick by touch-like pointer
            pg.evaluate('''async()=>{const c=document.getElementById('cv'),f=(k,x,y)=>c.dispatchEvent(new PointerEvent(k,{pointerId:5,pointerType:'touch',clientX:x,clientY:y,bubbles:true}));const a=[game.P.x,game.P.z];f('pointerdown',90,700);f('pointermove',90,640);await game.step(40);f('pointerup',90,640);console.log(a);window.__d=Math.hypot(game.P.x-a[0],game.P.z-a[1])}''');print('joystick moved',pg.evaluate('()=>__d'))
            pg.evaluate("()=>game.tp(-12,-16)");pg.evaluate("()=>document.querySelector('#party [data-k=huhu]').click()");st(5);pg.keyboard.down('Space');st(6);
            pg.keyboard.down('w');st(14);s('glide');ys=pg.evaluate('()=>game.P.y');st(20);print('glide',ys,pg.evaluate('()=>[game.P.y,game.P.glide]'));pg.keyboard.up('Space');pg.keyboard.up('w');st(30)
            pg.evaluate("()=>document.querySelector('#party [data-k=kong]').click()");pg.evaluate("()=>{game.tp(-10,58);game.setYaw(0);game.P.ry=0}");pg.keyboard.down('s');st(60);s('swim');print('swim',pg.evaluate('()=>[game.P.x,game.P.y,game.P.z,game.P.swim]'));pg.keyboard.up('s')
            pg.evaluate("()=>{game.tp(-25.5,-33.5);game.P.y=9;game.P.air=true}");st(26);s('bounce');
            pg.evaluate("()=>{game.tp(7.4,34.3);game.SAVE.shells=[...Array(26).keys()]}");st(20);print('label',pg.evaluate("()=>document.getElementById('bact').textContent"));s('shop0');pg.evaluate('async()=>{game.act();await game.step(2)}');s('shop');pg.evaluate("()=>document.querySelector('[data-hat=wizard]').click()");pg.evaluate("()=>document.querySelector('[data-hat=wizard]')&&0");s('shop2');pg.evaluate("()=>document.querySelector('#card [data-a=x]').click()");pg.evaluate("()=>document.querySelector('#party [data-k=bori]').click()");st(10);s('hat')
        pg.evaluate("()=>document.getElementById('mapb').click()");s('map');pg.evaluate("()=>document.querySelector('#card [data-a=x]').click()");pg.evaluate("()=>document.getElementById('pause').click()");s('menu');pg.evaluate("()=>document.querySelector('#card [data-a=ch]').click()");s('chap');pg.evaluate("()=>document.querySelector('#card [data-a=x]').click()");
        if t!='P':pg.evaluate('()=>{game.play(2)}');st(130);pg.wait_for_timeout(500);st(20);s('talk')
        pg.close()
    print('ERR',errs);open('shots/play.txt','w').write(' '.join(names));b.close()
