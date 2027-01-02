from pw import *
import json,base64,numpy as np
with sync_playwright() as p:
    b=launch(p);pg=b.new_page(viewport={'width':400,'height':400});serve(pg);pg.on('pageerror',lambda e:print('E',e));pg.goto('http://g.test/index.html');pg.wait_for_function('window.ready',timeout=150000)
    r=pg.evaluate("""async()=>{const out={};const real=AC;for(const k of['stroke','splash','old']){const O=new OfflineAudioContext(1,48000*4,48000);const keep=[AC,sfxB,noiseB];AC=O;sfxB=O.createGain();sfxB.gain.value=.8;sfxB.connect(O.destination);noiseB=O.createBuffer(1,96000,48000);const d=noiseB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;for(const q in WET)delete WET[q];SND.on=true;window.FFM=false;
      for(let i=0;i<3;i++)k==='old'?hiss(.4,1400,.3,.7,i*.31,500):water(k,k==='stroke'?.34:.42,1,i*1.15);const B=await O.startRendering();out[k]=Array.from(B.getChannelData(0)).map(v=>Math.round(v*1e4)/1e4);[AC,sfxB,noiseB]=keep}for(const q in WET)delete WET[q];return out}""");b.close()
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from scipy.io import wavfile
f,ax=plt.subplots(2,3,figsize=(15,6))
for i,k in enumerate(('old','stroke','splash')):
    a=np.array(r[k]);wavfile.write(f'/tmp/{k}.wav',48000,(np.clip(a,-1,1)*32767).astype('int16'));ax[0,i].plot(np.arange(len(a))/48000,a,lw=.4);ax[0,i].set_title(f'{k} peak {abs(a).max():.2f} rms {a.std():.3f}');ax[1,i].specgram(a+1e-9,1024,48000,noverlap=768,vmin=-120,vmax=-40);ax[1,i].set_ylim(0,5000)
plt.tight_layout();plt.savefig('/home/claude/shots/snd.png',dpi=70)
