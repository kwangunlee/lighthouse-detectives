import sherpa_onnx as s,numpy as np,json,re,subprocess,sys,hashlib,os
from scipy.signal import resample_poly
from fractions import Fraction
import difflib
D='sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
m=s.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin')
T=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=m,num_threads=2)))
G='sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17/'
R=s.OfflineRecognizer.from_sense_voice(model=G+'model.int8.onnx',tokens=G+'tokens.txt',language='ko',use_itn=False,num_threads=2)
def asr(a,sr):
    b=resample_poly(a,160,441 if sr==44100 else sr//100).astype(np.float32);q=R.create_stream();q.accept_waveform(16000,b);R.decode_stream(q);return q.result.text
V=dict(bori=(1,1.14,1.0),huhu=(3,1.05,1.0),kong=(5,1.27,.98),peli=(7,1.04,1.02),mei=(4,.97,.90),toto=(3,1.26,1.0),mole=(5,1.18,1.0),dalsu=(9,.94,.90),whale=(1,1.28,.95),whaleM=(4,1.04,.95))
SUB=[('1, 2, 3, 4, 5!','일, 이, 삼, 사, 오!'),('1부터 5까지','일부터 오까지'),('3번 집','삼 번 집'),('2번 쳐','두 번 쳐'),('3번 쳐','세 번 쳐'),('4번 쳐','네 번 쳐'),('…','... ')]
def spoken(t):
    for a,b in SUB:t=t.replace(a,b)
    return re.sub(r'\s+',' ',t).strip()
norm=lambda t:re.sub(r'[^가-힣]','',t)
from scipy.signal import butter,sosfilt,fftconvolve
_ir=None
def warm(a,sr):
    global _ir
    a=sosfilt(butter(2,85,'hp',fs=sr,output='sos'),a);low=sosfilt(butter(2,[140,420],'bp',fs=sr,output='sos'),a);air=sosfilt(butter(2,5200,'hp',fs=sr,output='sos'),a);a=a+.16*low-.10*air
    w=int(.012*sr);env=np.sqrt(np.convolve(a*a,np.ones(w)/w,'same')+1e-8);th=.09;gain=np.where(env>th,(th/env)**.38,1.);gain=np.convolve(gain,np.ones(w)/w,'same');a=a*gain
    if _ir is None:
        n=int(.20*sr);rg=np.random.RandomState(3);_ir=rg.normal(size=n)*np.exp(-np.arange(n)/(.045*sr));_ir=sosfilt(butter(2,[300,4200],'bp',fs=sr,output='sos'),_ir);_ir/=np.sqrt((_ir**2).sum())
    return (a+.045*fftconvolve(a,_ir)[:len(a)]).astype(np.float32)
EMO=dict(happy=(1.035,1.03),cheer=(1.06,1.06),wave=(1.03,1.02),sad=(.965,.88),shake=(1.03,1.04),think=(.985,.93),look=(1.0,.97),point=(1.02,1.02),nod=(1.0,1.0))
def one(k,t,seed,steps,act=''):
    sid,r,sp=V[k];er,es=EMO.get(act,(1,1));
    if not act and '!' in t:er,es=1.02,1.02
    if not act and '…' in t:er,es=.985,.92
    r*=er;sp*=es;c=s.GenerationConfig();c.sid=sid;c.speed=sp/r;c.num_steps=steps;c.extra={'lang':'ko','seed':str(seed)};g=T.generate(spoken(t),c);a=np.array(g.samples,np.float32);sr=g.sample_rate
    f=Fraction(1/r).limit_denominator(60);a=resample_poly(a,f.numerator,f.denominator).astype(np.float32)
    e=np.abs(a);w=int(.01*sr);env=np.convolve(e,np.ones(w)/w,'same');ix=np.where(env>.012)[0]
    if len(ix):a=a[max(0,ix[0]-int(.04*sr)):ix[-1]+int(.14*sr)]
    a=warm(a,sr);rms=np.sqrt((a[np.abs(a)>.02]**2).mean()+1e-9);a=a*(.13/rms);a=np.tanh(a*1.05)*.95;n=int(.012*sr);a[:n]*=np.linspace(0,1,n);a[-n*4:]*=np.linspace(1,0,n*4);return a,sr
L=json.load(open('lines.json'));bad=[]
for i,o in enumerate(L):
    k,t=o['k'],o['t'];h=hashlib.md5(('v2|'+k+'|'+t+'|'+o.get('a','')).encode()).hexdigest()[:10];o['h']=h
    if os.path.exists(f'clips/{h}.mp3') and 'score' in json.load(open(f'clips/{h}.json')):o.update(json.load(open(f'clips/{h}.json')));continue
    best=None
    for seed,st in((1,12),(7,14),(23,16)):
        a,sr=one(k,t,seed,st,o.get('a',''));h_=asr(a,sr);q=difflib.SequenceMatcher(None,norm(spoken(t)),norm(h_)).ratio()
        if best is None or q>best[0]:best=(q,a,sr,h_)
        if q>.92:break
    q,a,sr,h_=best;subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-ar','24000','-b:a','56k','-write_xing','0','-id3v2_version','0',f'clips/{h}.mp3'],input=a.tobytes(),check=True)
    m_=dict(score=round(q,3),dur=round(len(a)/sr,2),heard=h_);json.dump(m_,open(f'clips/{h}.json','w'),ensure_ascii=False);o.update(m_)
    if i%24==0:print(i,flush=True)
json.dump(L,open('done.json','w'),ensure_ascii=False)
sc=[o['score'] for o in L];print('mean',np.mean(sc),'dur',sum(o['dur'] for o in L),'bytes',sum(os.path.getsize(f"clips/{o['h']}.mp3") for o in L))
for o in sorted(L,key=lambda o:o['score'])[:22]:print(o['score'],o['k'],o['t'],'=>',o['heard'])
