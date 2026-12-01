import tinysoundfont as tsf, numpy as np, wave, sys
SR=44100
SF='/usr/share/sounds/sf2/TimGM6mb.sf2'

def render(events, secs, tail=3.0):
    s=tsf.Synth(samplerate=SR, gain=-6)
    sid=s.sfload(SF)
    for ch,(bank,prog) in events['programs'].items(): s.program_select(ch,sid,bank,prog, is_drums=(ch==9))
    evs=sorted(events['notes'], key=lambda e:e[0])  # (t, ch, key, vel, dur)
    q=[]
    for t,ch,k,v,d in evs: q.append((t,1,ch,k,v)); q.append((t+d,0,ch,k,0))
    q.sort(key=lambda e:(e[0],e[1]))
    out=[]; cur=0
    total=int((secs+tail)*SR)
    for t,on,ch,k,v in q:
        n=int(t*SR)-cur
        if n>0:
            buf=s.generate(n); out.append(np.frombuffer(buf,dtype=np.float32)); cur+=n
        if on: s.noteon(ch,k,v)
        else: s.noteoff(ch,k)
    if total>cur: out.append(np.frombuffer(s.generate(total-cur),dtype=np.float32))
    a=np.concatenate(out).reshape(-1,2)
    return a

def loopify(a, secs):
    n=int(secs*SR); base=a[:n].copy(); t=a[n:]
    base[:len(t)]+=t[:n]
    return base

def lofi(a, seed=1):
    from scipy.signal import butter, sosfilt
    sos=butter(2,5200,'low',fs=SR,output='sos'); a=sosfilt(sos,a,axis=0)
    rng=np.random.default_rng(seed)
    noise=rng.normal(0,0.004,a.shape); noise=sosfilt(butter(2,[800,6000],'band',fs=SR,output='sos'),noise,axis=0)
    crack=(rng.random(a.shape[0])>0.99997)*rng.normal(0,0.02,a.shape[0]); a=a+noise+crack[:,None]
    # soft reverb
    ir=rng.normal(0,1,int(1.6*SR))*np.exp(-np.linspace(0,7,int(1.6*SR))); ir/=np.abs(ir).sum()/8
    from scipy.signal import fftconvolve
    wet=np.stack([fftconvolve(a[:,c],ir)[:len(a)] for c in range(2)],1)
    a=0.8*a+0.25*wet
    a=np.tanh(a*1.2)
    a/=np.abs(a).max()+1e-9; return a*0.85

def save(a,path):
    x=(np.clip(a,-1,1)*32767).astype('<i2')
    w=wave.open(path,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()

def chord_notes(root, kind):
    iv={'m7':[0,3,7,10],'maj7':[0,4,7,11],'6':[0,4,7,9],'m9':[0,3,7,10,14],'add9':[0,4,7,14],'7':[0,4,7,10],'sus2':[0,2,7,12]}[kind]
    return [root+i for i in iv]

def track(prog, bpm, bars, keys_prog=4, pad=89, bass=33, swing=0.0, drums=True, arp=False, seed=1):
    beat=60/bpm; secs=bars*4*beat
    N=[]
    for b in range(bars):
        root,kind=prog[b%len(prog)]; t0=b*4*beat
        cn=chord_notes(root+48,kind)
        # keys: two hits per bar
        for hit,(off,dur,vel) in enumerate([(0,2.6,62),(2.5,1.4,50)]):
            for i,k in enumerate(cn):
                N.append((t0+off*beat+i*0.012,0,k,vel-4*i,dur*beat))
        # pad whole bar
        for k in cn[:3]: N.append((t0,1,k+12,38,4*beat))
        # bass
        N.append((t0,2,root+36,78,1.8*beat)); N.append((t0+2.5*beat,2,root+36+7,60,1.2*beat))
        if arp:
            seq=cn+[cn[1]+12]
            for j in range(8):
                N.append((t0+j*0.5*beat+(swing*beat if j%2 else 0),3,seq[j%len(seq)]+12,46,0.45*beat))
        if drums:
            for j in range(4):
                tt=t0+j*beat
                if j in (0,):N.append((tt,9,36,70,0.2))
                if j==2: N.append((tt+0.5*beat,9,36,52,0.2))
                if j in (1,3): N.append((tt,9,38,46,0.2))
                for h in range(2): N.append((tt+h*0.5*beat+(swing*beat if h else 0),9,42,30+8*(h==0),0.1))
    ev={'programs':{0:(0,keys_prog),1:(0,pad),2:(0,bass),3:(0,11),9:(128,0)},'notes':N}
    a=render(ev,secs); a=loopify(a,secs); return lofi(a,seed), secs

TR={
 'gece':  dict(prog=[(9,'m9'),(5,'maj7'),(0,'maj7'),(7,'6')], bpm=80, bars=4, keys_prog=4, swing=0.08, seed=1),
 'sabah': dict(prog=[(2,'maj7'),(7,'add9'),(11,'m7'),(9,'sus2')], bpm=80, bars=4, keys_prog=0, arp=True, swing=0.06, seed=2),
 'akis':  dict(prog=[(4,'m7'),(0,'maj7'),(7,'6'),(2,'7')], bpm=120, bars=6, keys_prog=4, arp=True, swing=0.1, seed=3),
}
for name,kw in TR.items():
    a,secs=track(**kw); save(a,f'{name}.wav'); print(name, round(secs,2))
