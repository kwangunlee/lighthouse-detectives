import json,numpy as np,os
L=json.load(open('/home/claude/tts/done.json'))
for c in range(7):
    b=bytearray();h={}
    for o in L:
        if o['c']!=c:continue
        d=open(f"/home/claude/tts/clips/{o['h']}.mp3",'rb').read();h[o['k']+'|'+o['t']]=[len(b),len(d),o['dur']];b+=d
    j=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode()
    while len(j)%4:j+=b' '
    open(f'/home/claude/v2/voice{c}.bin','wb').write(np.array([len(j)],np.uint32).tobytes()+j+bytes(b));print(c,len(h),(len(j)+len(b))//1024,'KB')
