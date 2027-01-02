import sys,time
from pw import *
# auto.py W H chapter prefix [stepPerShot]
W,H,ch,pre=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
sols={'flags':None}
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':W,'height':H});serve(pg);errs=[]
    pg.on('console',lambda m:errs.append(m.text[:400]) if m.type=='error' and 'ERR_FAILED' not in m.text else None);pg.on('pageerror',lambda e:errs.append('PAGE '+str(e)+(e.stack or '')[:400]))
    pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    pg.evaluate('()=>{game.auto(false);game.SAVE.voice=false;game.play(%d)}'%ch)
    n=0;names=[];last='';t0=time.time();idle=0;NEXT=ch+1
    def snap(tag):
        global n
        nm=f'{pre}{n:02d}';n+=1;pg.evaluate('()=>game.draw()');pg.screenshot(path=f'shots/{nm}.png');names.append((nm,tag));print(nm,tag,flush=True)
    while time.time()-t0<float(sys.argv[5] if len(sys.argv)>5 else 250):
        pg.evaluate('async()=>await game.step(18)')
        st=pg.evaluate('''()=>({film:game.film,txt:document.getElementById('txt').textContent,full:!document.getElementById('low').hidden,pick:!document.getElementById('pick').hidden,win:!document.getElementById('win').hidden,tap:game.tap,busy:game.busy,goals:game.goals,act:!document.getElementById('bact').hidden,q:document.getElementById('qt').textContent,fade:document.getElementById('fade').classList.contains('on'),drag:!!onDrag,pz:!!PZ,ch:game.SAVE.ch,now:NOW,cred:!document.getElementById('cred').hidden,who:document.getElementById('who').textContent})''')
        if len(sys.argv)>6 and st['now']==6 and not st['fade'] and st['ch']<6: # HUB
            pg.evaluate('async()=>await game.step(40)');snap('자유 시간 '+st['q'])
            lab=pg.evaluate("async()=>{game.tp(BPOS[0]+1.2,BPOS[1]+1.2);await game.step(10);const t=document.getElementById('bact').textContent;game.act();await game.step(4);const b=document.querySelector('[data-a=cont]');const r=t+' / '+(b?b.textContent:'없음');b&&b.click();return r}");print('  별 지도',lab,flush=True)
            for _ in range(80):
                pg.evaluate('async()=>{await game.step(6);await new Promise(r=>setTimeout(r,20))}')
                if pg.evaluate("()=>NOW<6&&!document.getElementById('fade').classList.contains('on')"):break
            last='';continue
        if st['now']!=ch and not st['fade']:
            print('CHAPTER',ch,'->',st['now'],round(time.time()-t0),flush=True)
            if len(sys.argv)>6 and st['now']<6:ch=st['now'];last='';continue  # FULL
            snap('NEXT CHAPTER '+str(st['now']));break
        key=(st['who']+st['txt']) if st['full'] else st['q']
        if st['fade']:continue
        if st['cred'] and last!='cred':snap('credits');last='cred';continue
        if st['win']:
            pg.evaluate('async()=>await game.step(6)');snap('win');pg.evaluate("()=>document.getElementById('bwin').click()");continue
        if st['drag']:
            if pg.evaluate("()=>!!PZ&&PZ.pc.some(m=>!m.ok)"):
                snap('star puzzle')
                pg.evaluate('''async()=>{const q=PZ;for(const m of q.pc){if(m.ok)continue;for(let k=0;k<4&&m.rot;k++){const a=game.scr(m.position.x,m.position.y,m.position.z);game.drag('down',...a);game.drag('up',...a);await game.step(9)}const a=game.scr(m.position.x,m.position.y,q.C.z+.12),c=game.scr(q.C.x+m.cx,q.C.y+m.cy,q.C.z+.12);game.drag('down',...a);game.drag('move',(a[0]+c[0])/2,(a[1]+c[1])/2);game.drag('move',...c);game.drag('up',...c);await game.step(8)}}''');continue
            snap('beam') if last!='beam' else None;last='beam'
            pg.evaluate('''async()=>{for(let i=0;i<60&&Math.abs(WD)>.05;i++){game.drag('move',0,0,WD>0?-8:8,0);await game.step(1)}}''');snap('beam found');pg.evaluate('async()=>await game.step(40)');continue
        if pg.evaluate("()=>game.gn>0&&!document.getElementById('pick').hidden&&document.getElementById('pick').className==='one'"):
            g=pg.evaluate('()=>game.gn');wr=names and not any('인사 틀림' in t for _,t in names)
            k=g+1 if wr else g
            for _ in range(k):pg.evaluate("async()=>{document.querySelector('#pick button').click();await game.step(4)}")
            snap(('인사 틀림 ' if wr else '인사 ')+str(g));pg.evaluate('async()=>await game.step(60)');last='';continue
        if st['pick'] and not st['busy']:
            if key!=last:
                pg.evaluate('async()=>await game.step(50)');snap('pick '+st['txt'][:30]);last=key
            ok=pg.evaluate('''()=>{const b=[...document.querySelectorAll('#pick button')];window.__i=((window.__i??-1)+1)%b.length;b[window.__i].click();return window.__i}''');continue
        if st['tap'] and not st['busy']:
            if last!='tap'+str(st['tap'])+str(ch):pg.evaluate('async()=>await game.step(60)');snap('minigame');last='tap'+str(st['tap'])+str(ch)
            if ch==2:
                pg.evaluate('''async()=>{let o=[3,1,5,2,4],id=n=>[3,1,5,2,4].indexOf(n);for(let k=0;k<5;k++)if(o[k]!==k+1){const a=o[k],b=k+1;game.hit(id(a));await game.step(3);game.hit(id(b));await game.step(22);o[o.indexOf(b)]=a;o[k]=b;if(!game.tap)break}}''')
            elif ch==3:
                pg.evaluate('''async()=>{const S=DRQ.slice(),n0=[...document.querySelectorAll('#slots i.on')].length;if(!window.__miss){window.__miss=1;game.hit((S[0]+1)%4);await game.step(30)}else for(const i of S){if(!game.tap)break;game.hit(i);await game.step(10)}}''')
            elif ch==4:
                pg.evaluate('''async()=>{for(const[i,t]of PIPE.entries())if(t.sol>=0)for(let k=0;k<8&&game.tap&&(t.ty?(t.rot-t.sol)%2:(t.rot-t.sol)%4);k++){game.hit(i);await game.step(8)}}''')
            continue
        if st['film']:
            if key!=last and st['full']:
                pg.evaluate('async()=>await game.step(8)');snap(st['who']+': '+st['txt'][:40]);last=key
            pg.evaluate('()=>{game.adv();game.adv()}');continue
        # free: walk to goal
        if key!=last:snap('quest '+st['q']);last=key;
        if ch==1 and '버섯' in st['q']:
            pg.evaluate('async()=>{const P=game.P;P.x=-25.5;P.z=-33.5;P.y=9;P.air=true;P.vy=0;await game.step(60)}');continue
        if ch==1 and '딸기 케이크를 골라' in st['q']:
            global_i=globals().get('global_i',-1)+1;x,z=[(.4,40.6),(4.4,40.6),(2.4,41.0)][global_i%3];pg.evaluate('async([x,z])=>{game.tp(x+.2,z-1.3);await game.step(6)}',[x,z]);snap('케이크 %d'%global_i);pg.evaluate('async()=>{game.act();await game.step(3)}');last='';continue
        gd=pg.evaluate('()=>{if(!GD.g)return 99;const p=gpos(GD.g);return Math.hypot(P.x-p.x,P.z-p.z)}')
        if st['act'] and st['goals'] and gd<2.6:pg.evaluate('async()=>{game.act();await game.step(2)}');continue
        if st['goals']:
            if ch==1 and '버섯' in st['q']:
                pg.evaluate('async()=>{const P=game.P;P.x=-25.5;P.z=-33.5;P.y=8;P.air=true;P.vy=0;await game.step(50)}');continue
            if ch==0 and '점프' in st['q']:pg.evaluate('()=>game.tp(2.2,-28.6)');continue
            r=pg.evaluate('''async()=>{await game.step(1);const t=GD.g&&gpos(GD.g);if(!t||!GD.b)return['없음'];let n=0,st=0,best=1e9;const wet0=window.WET_||0;for(;n<240&&ctl&&GD.g;n++){const p=gpos(GD.g),d=Math.hypot(P.x-p.x,P.z-p.z);if(d<1.9)break;if(GD.len<best-.2){best=GD.len;st=0}else if(++st>110)return['막힘',+P.x.toFixed(1),+P.z.toFixed(1),+p.x.toFixed(1),+p.z.toFixed(1),+GD.len.toFixed(1)];const q=along(GD.b,Math.max(0,GD.b.len-1.7)),a=Math.atan2(q[0]-P.x,q[1]-P.z);CAM.yaw=0;IN.jx=Math.sin(a);IN.jy=Math.cos(a);if(st===50)IN.jump=true;update(1/30)}IN.jx=IN.jy=0;await game.step(3);return n}''')
            if isinstance(r,list):
                print('  안내',r,st['q'],flush=True);pg.evaluate('''async()=>{const g=game.goals[0];if(!g)return;const P=game.P,d=Math.hypot(P.x-g[0],P.z-g[1]);if(d>2)game.tp(g[0]+(P.x-g[0])/d*1.9,g[1]+(P.z-g[1])/d*1.9);await game.step(4)}''')
        elif ch==0:pg.evaluate('()=>{game.P.x+=1;}')
    print('ERR',errs[:6]);print('time',round(time.time()-t0))
    open(f'shots/{pre}.txt','w').write('\n'.join(a for a,_ in names));b.close()
