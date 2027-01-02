import json,base64,sys
from PIL import Image
import io
P=json.load(open('plan.json',encoding='utf8'));S=json.load(open('strokes.json',encoding='utf8'))
# 어미 모: 꿰뚫는 가로획을 맨 나중에 (한국 필순 원칙)
m=S['母']
if m['m'][3][0][0]<300:
    for k in('s','m'):m[k][3],m[k][4]=m[k][4],m[k][3]
js=open('core.js',encoding='utf8').read();J=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
for a,b in(('/*DATA*/{}',J(S)),('/*LINE*/{}',J({l['id']:[l['k'],l['t']] for l in P['L']})),('/*CH*/{}',J({c:v[:3] for c,v in P['CH'].items()})),('/*WORD*/{}',J(P['W'])),('/*PLAN*/[]',J(P['PLAN']))):
    assert js.count(a)==1;js=js.replace(a,b)
open('hanja.js','w',encoding='utf8').write(js);print('hanja.js',len(js)//1024,'KB')
