# 여러 화면 크기에서 미니게임 물체와 단추가 실제로 눌리는 자리에 있는지
import sys,pw
if len(sys.argv)>1:pw.ROOT=sys.argv[1]
from pw import *
SZ=[(390,844),(390,664),(360,560),(412,740),(844,390),(844,330),(740,300),(1280,720),(768,1024)]
with sync_playwright() as p:
    b=launch(p)
    for W,H in SZ:
        pg=b.new_page(viewport={'width':W,'height':H},has_touch=True);serve(pg);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
        r=pg.evaluate("""async()=>{game.auto(false);game.SAVE.voice=false;const out=[];const vis=e=>{const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,h=document.elementFromPoint(x,y);return r.top>=0&&r.bottom<=innerHeight&&r.left>=0&&r.right<=innerWidth&&h&&(h===e||e.contains(h))};
          const cv=document.getElementById('cv');const tapVis=()=>TAP.map(t=>{const c=V3();t.o.getWorldPosition(c);c.y+=t.y;const[x,y]=game.scr(c.x,c.y,c.z);const h=document.elementFromPoint(x,y);return h===cv?'ok':(x|0)+','+(y|0)+':'+(h?h.id||h.tagName+'.'+h.className+'<'+(h.parentElement&&h.parentElement.id):'밖')});
          for(const ch of[2,3,4]){game.play(ch);let last='',same=0;for(let i=0;i<1500;i++){await game.step(8);if(NOW!==ch&&NOW>=0)break;
              const pk=document.getElementById('pick'),wn=document.getElementById('win');
              if(!wn.hidden){const B=document.getElementById('bwin');if(!vis(B))out.push([ch,'별 조각 단추 가림',B.getBoundingClientRect().bottom|0]);B.click();continue}
              if(game.tap){await game.step(50);const v=tapVis();if(v.some(x=>x!=='ok'))out.push([ch,'놀이',v]);
                if(ch===2){const o=[3,1,5,2,4],id=n=>[3,1,5,2,4].indexOf(n);for(let k=0;k<5;k++)if(o[k]!==k+1){const a=o[k],b=k+1;game.hit(id(a));await game.step(3);game.hit(id(b));await game.step(22);o[o.indexOf(b)]=a;o[k]=b;if(!game.tap)break}}
                else if(ch===3){const S=DRQ.slice(),n0=[...document.querySelectorAll('#slots i.on')].length;if(!window.__miss){window.__miss=1;game.hit((S[0]+1)%4);await game.step(30)}else for(const i of S){if(!game.tap)break;game.hit(i);await game.step(10)}}
                else for(const[i,t]of PIPE.entries())if(t.sol>=0)for(let k=0;k<8&&game.tap&&(t.ty?(t.rot-t.sol)%2:(t.rot-t.sol)%4);k++){game.hit(i);await game.step(8)}
                continue}
              if(!pk.hidden&&pk.children.length&&!document.getElementById('low').hidden&&!game.busy){const bs=[...pk.querySelectorAll('button')];if(!bs.every(vis)&&!out.some(o=>o[0]===ch&&o[1]==='고르기 카드 가림'))out.push([ch,'고르기 카드 가림',bs.map(b=>{const r=b.getBoundingClientRect();return(r.top|0)+'~'+(r.bottom|0)}).join(' ')]);window._p=((window._p??-1)+1)%bs.length;bs[window._p].click();continue}
              if(game.film){game.adv();game.adv();continue}
              if(!document.getElementById('bact').hidden&&game.goals.length&&Math.hypot(game.P.x-game.goals[0][0],game.P.z-game.goals[0][1])<2.9){game.act();await game.step(2);continue}
              if(game.goals.length){const g=game.goals[0],P=game.P,d=Math.hypot(P.x-g[0],P.z-g[1]);if(d>1.7)game.tp(g[0]+(P.x-g[0])/d*1.6,g[1]+(P.z-g[1])/d*1.6)}}
            out.push([ch,'끝',NOW])}return out}""")
        print(W,H,[x for x in r if x[1]!='끝'],'끝:',[x[2] for x in r if x[1]=='끝'],errs[:2],flush=True);pg.close()
    b.close()
