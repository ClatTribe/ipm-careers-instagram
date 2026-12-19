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
sfx=np.zeros(int(D*SR)); W,P,Ch=whoosh(),pop(),chime()
for x,a,g in [(W,0.05,0.5),(P,0.6,0.4),(P,5.6,0.45),(P,8.62,0.6),(P,9.46,0.55),(W,11.0,0.5),(W,17.03,0.55),(W,21.23,0.5),(W,23.18,0.45)]: place(sfx,x,a,g)
b=bed(D); b=b/np.abs(b).max()
env=np.full(len(b),0.2); 
for a0,a1,v in [(14.73,17.23,0.27)]:
    i0,i1=int(a0*SR),int(a1*SR); env[i0:i1]=np.full(i1-i0,v)
env=np.convolve(env,np.ones(4800)/4800,mode='same')
fade=np.ones(len(b)); n0=int(0.6*SR); fade[:n0]=np.linspace(0,1,n0); n1=int(1.2*SR); fade[-n1:]=np.linspace(1,0,n1)
mix=np.clip(sfx*0.35+b*env*fade,-1,1)
with wave.open(out,'wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes())
print('ok')
