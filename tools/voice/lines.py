import re,json
s=open('/home/claude/v2/story.js').read()+'\n'+open('/home/claude/v2/open.js').read();K='bori huhu kong peli mei toto mole dalsu crab whale whaleM'.split();L={};C={};ACT={}
# chapter boundaries
fn=[('prologue',0),('ch1',1),('ch2',2),('ch3',3),('ch4',4),('ch5',5)];pos=sorted((s.index('async function %s()'%f),i) for f,i in fn)
def ch(p):
    r=6
    for a,i in pos:
        if p>=a:r=i
    e=s.index('async function roam(');return r if pos[0][0]<=p<e else 6
def add(k,t,p):
    if re.search('[가-힣]',t):L.setdefault((k,t),ch(p))
J="'((?:[^'\\\\]|\\\\.)*)'";k_="'(%s)'"%'|'.join(K)
for m in re.finditer(r"(?:say|quick|hint)\(%s,%s"%(k_,J),s):add(m[1],m[2],m.start())
for m in re.finditer(r"hint\(%s,\w+\?%s:%s"%(k_,J,J),s):add(m[1],m[2],m.start());add(m[1],m[3],m.start())
for m in re.finditer(r"\[%s,%s"%(k_,J),s):add(m[1],m[2],m.start())
for m in re.finditer(r"k:%s,(?:t|[a-z]+:[^{}]*?t):%s"%(k_,J),s):add(m[1],m[2],m.start())
for m in re.finditer(r"t:%s,k:%s"%(J,k_),s):add(m[2],m[1],m.start())
for m in re.finditer(r"choose\('(huhu|bori)',%s,\[(.*?)\]\)"%J,s):
    add(m[1],m[2],m.start())
    for q in re.finditer(r"t:%s"%J,m[3]):add(m[1],q[1],m.start())
for m in re.finditer(r"'(?:choco|melon)',%s"%J,s):add('bori',m[1],s.index('async function ch1()')+1)
for m in re.finditer(r"greet\(\d,%s"%J,s):add('bori',m[1],m.start())
for m in re.finditer(r"quiz\(\[(.*?)\]\)",s):
    for q in re.finditer(r"\[%s,(?:true|false),%s,%s\]"%(J,J,J),m[1]):[add('huhu',q[i],m.start()) for i in(1,2,3)]
i=s.index('const CHAT={');c=s[i:s.index('};',i)]
for m in re.finditer(r"(\w+):\[((?:%s,?)+)\]"%J,c):
    for q in re.finditer(J,m[2]):add(m[1],q[1],i)
# special templates
for n in(3,4):add('toto',f'이제 네 차례야! {n}번 쳐 줘.',s.index('이제 네 차례야'))
add('toto','이제 네 차례야!',s.index('이제 네 차례야'))
i=s.index("quick('bori',[");m=re.search(r"quick\('bori',\[(.*?)\]\[",s[i:])
for q in re.finditer(J,m[1]):add('bori',q[1],i)
L={k:v for k,v in L.items() if '${' not in k[1]}
for k in('huhu','toto','bori'):pass
for m in re.finditer(r"(?:say|quick)?[\(\[]%s,%s,'(happy|sad|cheer|shake|think|look|nod|wave|point)'"%(k_,J),s):ACT[(m[1],m[2])]=m[3]
P0=s.index('async function prologue()');
for (a,b) in list(L):
    if L[(a,b)]==6 and 0<=s.find(b)<P0 and s.find(b)>s.index('let STARY'):L[(a,b)]=0
O=[dict(k=a,t=b,c=c,a=ACT.get((a,b),'')) for (a,b),c in L.items()];json.dump(O,open('lines.json','w'),ensure_ascii=False,indent=0)
from collections import Counter;print(len(O),Counter(o['c'] for o in O),Counter(o['k'] for o in O),sum(len(o['t']) for o in O))
