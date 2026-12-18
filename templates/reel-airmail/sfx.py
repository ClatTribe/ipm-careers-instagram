# Synthesises all SFX + a soft lofi bed (no downloads, no credits) and mixes them on a timeline.
import numpy as np, scipy.signal as ss, wave, sys
SR=48000; rng=np.random.default_rng(7)
def t(d): return np.arange(int(d*SR))/SR
def norm(x,p=0.9): return x/ (np.abs(x).max()+1e-9)*p
def bp(x,lo,hi,o=2): return ss.sosfilt(ss.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,'high',fs=SR,output='sos'),x)
def whoosh(d=0.55):
    n=rng.standard_normal(int(d*SR)); tt=t(d); out=np.zeros_like(n)
    # sweep band centre up then down in chunks
    seg=480
    for i in range(0,len(n),seg):
        ph=i/len(n); fc=400+3200*np.sin(np.pi*ph)**1.5
        out[i:i+seg]=bp(n[max(0,i-2000):i+seg],fc*0.6,fc*1.4)[-len(n[i:i+seg]):]
    env=np.sin(np.pi*np.clip(tt/d,0,1))**2*np.exp(-1.2*tt/d)
    return norm(out*env,0.5)
def pop():
    tt=t(0.12); f=900*np.exp(-tt*28)+260; ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*np.exp(-tt*38); x[:96]+=rng.standard_normal(96)*0.3*np.linspace(1,0,96)
    return norm(x,0.6)
def tick():
    tt=t(0.05); x=np.sin(2*np.pi*3200*tt)*np.exp(-tt*160)+hp(rng.standard_normal(len(tt)),4000)*np.exp(-tt*400)*0.6
    return norm(x,0.35)
def marker(d=0.65):
    tt=t(d); n=bp(rng.standard_normal(len(tt)),1800,6500)
    strokes=0.55+0.45*np.abs(np.sin(2*np.pi*5.5*tt+0.6*np.sin(2*np.pi*1.3*tt)))
    env=np.clip(tt/0.04,0,1)*np.clip((d-tt)/0.08,0,1)
    return norm(n*strokes*env,0.32)
def chime():
    tt=t(1.8); x=np.zeros_like(tt)
    for f,a,dl in [(1046.5,1,0),(1568,0.6,0.09),(2093,0.4,0.18),(3136,0.15,0.18)]:
        m=tt>=dl; tx=tt[m]-dl; x[m]+=a*np.sin(2*np.pi*f*tx)*np.exp(-tx*2.6)
    return norm(x,0.45)
def bed(d):
    # warm pad + mellow keys arpeggio, lofi-ish, 80 bpm
    tt=t(d); x=np.zeros_like(tt)
    chords=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]  # Fmaj7 Em7 Dm7 Cmaj7
    bar=60/80*4
    for i in range(int(d/bar)+1):
        ch=chords[i%4]; s0=i*bar
        for k,nn in enumerate(ch):
            f=440*2**((nn-69)/12); m=(tt>=s0)&(tt<s0+bar+0.6); tx=tt[m]-s0
            env=np.clip(tx/0.6,0,1)*np.clip((bar+0.6-tx)/0.6,0,1)
            x[m]+=0.18*env*(np.sin(2*np.pi*f*tx)+0.3*np.sin(2*np.pi*2*f*tx+0.3))*(1+0.003*np.sin(2*np.pi*0.3*tx))
        # sub
        f=440*2**((ch[0]-12-69)/12); m=(tt>=s0)&(tt<s0+bar); tx=tt[m]-s0
        x[m]+=0.22*np.sin(2*np.pi*f*tx)*np.clip(tx/0.05,0,1)*np.exp(-tx*0.5)
        # keys arpeggio eighths
        for j in range(8):
            nn=ch[[0,2,1,3,2,1,3,2][j]]+12; f=440*2**((nn-69)/12); st=s0+j*bar/8
            m=(tt>=st)&(tt<st+0.9); tx=tt[m]-st
            x[m]+=0.07*np.sin(2*np.pi*f*tx+0.8*np.sin(2*np.pi*f*tx)*np.exp(-tx*6))*np.exp(-tx*3.2)
    x=lp(x,2600)
    # soft hats on offbeats + gentle crackle
    for b in np.arange(bar/8, d, bar/4):
        i=int(b*SR); h=hp(rng.standard_normal(1200),7000)*np.exp(-np.arange(1200)/150)*0.025
        x[i:i+len(h)]+=h[:len(x)-i]
    cr=(rng.random(len(tt))>0.9993)*rng.standard_normal(len(tt))*0.02
    x+=lp(cr,5000)
    return x
def thud():
    tt=t(0.35); f=120*np.exp(-tt*9)+45; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10)
    x+=lp(rng.standard_normal(len(tt)),900)*np.exp(-tt*30)*0.5
    return norm(x,0.8)
def place(buf,x,at,g=1.0):
    i=int(at*SR); x=x[:max(0,len(buf)-i)]; buf[i:i+len(x)]+=x*g
D=float(sys.argv[1]); out=sys.argv[2]
sfx=np.zeros(int(D*SR))
W,P,T,M,Ch,Th=whoosh(),pop(),tick(),marker(),chime(),thud()
ev=[(P,0.05,0.5),(M,3.25,0.6),(W,5.2,0.7),(P,5.45,0.7),
 (W,6.6,0.6),(P,7.0,0.6),(P,7.95,0.6),(Th,9.78,0.9),
 (W,10.6,0.6),(P,11.9,0.5),(M,13.97,0.6),
 (W,15.15,0.6),(T,18.55,0.6),(P,18.77,0.5),
 (W,22.25,0.6),(Th,23.54,0.95),(P,24.7,0.5),
 (W,27.45,0.6),(T,30.66,0.7),(T,31.98,0.7),(T,32.98,0.7),
 (W,34.05,0.6),(P,36.25,0.6),(Ch,36.4,0.6)]
for x,a,g in ev: place(sfx,x,a,g)
b=bed(D); b=b/np.abs(b).max()*0.10
fade=np.ones_like(b); n=int(1.5*SR); fade[-n:]=np.linspace(1,0,n); fade[:int(0.4*SR)]=np.linspace(0,1,int(0.4*SR))
mix=sfx*0.55+b*fade
mix=np.clip(mix,-1,1)
with wave.open(out,'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
