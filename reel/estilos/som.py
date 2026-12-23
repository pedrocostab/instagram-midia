"""Trilha + efeitos: python3 som.py <pasta> [id ...]. Efeitos em roteiros.json: "sons":["hit palavra@fala", ...] (hit ding pop coin sobe digita alarme sino gelo onda tique)"""
import numpy as np,json,wave,sys
from pathlib import Path
D=Path(sys.argv[1]);R=json.loads((D/'roteiros.json').read_text())
SR=48000;T=json.load(open(D/'tempos.json'));rng=np.random.default_rng(1)
def env(n,a,d):t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-t/d)
def osc(f,d,k='sin'):
    t=np.arange(int(d*SR))/SR;p=(np.cumsum(f)/SR if np.ndim(f) else f*t)
    return {'sin':np.sin(2*np.pi*p),'sq':np.sign(np.sin(2*np.pi*p))*.5,'tri':2*np.abs(2*(p%1)-1)-1,'saw':sum(np.sin(2*np.pi*p*h)/h for h in range(1,7))*.5}[k]
def put(b,x,t,g=1):
    i=int(max(0,t)*SR);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=x*g
def noise(d,lo=0,hi=20000):
    n=int(d*SR);F=np.fft.rfft(rng.normal(size=n));f=np.fft.rfftfreq(n,1/SR);F[(f<lo)|(f>hi)]=0;x=np.fft.irfft(F,n);return x/np.abs(x).max()
def kick():n=int(.25*SR);t=np.arange(n)/SR;return osc(45+110*np.exp(-t*30),.25)[:n]*env(n,.002,.09)
def hat():x=noise(.06,7000);return x*env(len(x),.001,.015)
def clap():x=noise(.16,900,6000);return x*env(len(x),.002,.045)
def note(f,d,k,a=.005,dd=None):x=osc(f,d,k);return x*env(len(x),a,dd or d*.45)
def whoosh():x=noise(.4,300,5000);n=len(x);return x*np.sin(np.linspace(0,np.pi,n))**2
def hit():n=int(.9*SR);t=np.arange(n)/SR;y=osc(38+70*np.exp(-t*14),.9)[:n]*env(n,.002,.28);z=noise(.9,80,3500)*env(n,.001,.08);return y+.5*z
def coin():return np.concatenate([note(988,.07,'sq'),note(1319,.3,'sq',.002,.1)])*.6
def pop():n=int(.09*SR);t=np.arange(n)/SR;return osc(420+900*t/.09,.09)[:n]*env(n,.002,.03)
def risc():x=noise(.22,1800,6500);return x*np.abs(np.sin(np.linspace(0,9,len(x))))*.5
def ding():return note(1568,.6,'sin',.002,.16)+.5*note(2093,.6,'sin',.002,.12)
def sobe(d):n=int(d*SR);f=np.linspace(180,1100,n)**1;return osc(f,d,'tri')[:n]*np.linspace(.1,1,n)
m=lambda k:440*2**((k-69)/12)
S={'mercado':(108,'tri',[48,45,53,55],'up'),'agents':(138,'sq',[45,41,48,43],'arp'),'unbroken':(92,'saw',[38,38,34,36],'ep')}
def digita():
    y=np.zeros(int(1.8*SR))
    for j in range(24):put(y,note(1200,.03,'sq',.001,.01),j*.072,.6)
    return y
def alarme():return np.concatenate([note(740,.13,'sq',.004,.2),note(554,.13,'sq',.004,.2)]*3)*.55
def sino():
    y=np.zeros(int(2.2*SR))
    for j,k in enumerate([72,76,79,84]):put(y,note(m(k),1.5,'sin',.003,.5),j*.17,.5)
    return y
def gelo():
    y=np.zeros(int(1.4*SR))
    for j in range(9):put(y,noise(.12,300+j*200,6000)*env(5760,.001,.03),j*.1+rng.random()*.04,.7)
    put(y,hit(),.15,.9);return y
def onda():x=noise(2.2,80,1100);return x*np.sin(np.linspace(0,np.pi,len(x)))**2*.9
def tique():
    y=np.zeros(int(2.4*SR))
    for j in range(8):put(y,noise(.03,2000,8000)*env(1440,.001,.006),j*.3,.9)
    return y
EF={'hit':(hit,.75),'ding':(ding,.33),'pop':(pop,.6),'coin':(coin,.35),'sobe':(lambda:sobe(1.6),.09),'digita':(digita,.25),'alarme':(alarme,.22),'sino':(sino,.35),'gelo':(gelo,.7),'onda':(onda,.55),'tique':(tique,.5)}
for k in (sys.argv[2:] or R):
    pf=R[k]['perfil'];bpm,wv,ch,md=S[pf];dur=T[k]['dur'];N=int(dur*SR);M=np.zeros(N);F=np.zeros(N);b=60/bpm;q=T[k]['cues'];WD=T[k]['words'];v0=R[k].get('virada',3);tom=sum(map(ord,k))%4-1
    for i in range(int(dur/b)+1):
        t=i*b;r=ch[(i//4)%4]+tom;on=not(q[v0]-.6<t<q[v0])
        if on:
            if md!='up' or i%2==0:put(M,kick(),t,.75)
            if i%2 and md!='ep':put(M,clap(),t,.2)
            for h in(0,.5):put(M,hat(),t+h*b,.1)
        if md=='ep':
            for h in(0,.5):put(M,note(m(r+12*(h>0)),b*.5,wv),t+h*b,.26)
            if i%4==0:
                for x in(0,3,7,12):put(M,note(m(r+24+x),b*4,'tri',.3,b*3),t,.06)
        else:put(M,note(m(r-12),b*.9,'tri'),t,.4)
        tr=[0,3 if (i//4)%4==(1 if md=='up' else 0) else 4,7]
        if md=='arp':
            for j in range(4):put(M,note(m(r+24+[0,tr[1],7,12][j]),b*.25,'sq'),t+j*b/4,.13)
        if md=='up':
            for x in tr:put(M,note(m(r+12+x),b*.5,'tri',.004,.12),t+b/2,.13)
            if i%2==0:put(M,note(m(r+24+tr[(i//2)%3]),b*.6,'sin',.002,.12),t,.13)
    for c in q[1:]:put(F,whoosh(),c-.25,.32)
    put(F,hit(),0,.5)
    for e in R[k].get('sons',[]):
        n,al=e.split(' ');pal,fa=al.rsplit('@',1);c=[x[1] for x in WD if x[3]==int(fa) and x[0].lower().startswith(pal)]
        if not c:print('  aviso: palavra não achada',k,e);continue
        f,g=EF[n];put(F,f(),c[0]-.05,g)
    if pf=='mercado':
        for w in WD:put(F,risc(),w[1],.15)
    if pf=='unbroken':
        for w in WD[::3]:put(F,noise(.05,500,4000)*env(2400,.001,.012),w[1],.3)
    a=wave.open(str(D/'aud'/f'{k}.wav'));v=np.frombuffer(a.readframes(-1),np.int16)/32768;v=np.pad(v,(0,max(0,N-len(v))))[:N]
    e=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=1-.55*np.clip(e/.05,0,1)
    M/=np.abs(M).max();x=v/np.abs(v).max()*.85+M*.19*duck+F*.32*(1-.3*np.clip(e/.05,0,1))
    fd=np.ones(N);fd[-2000:]=np.linspace(1,0,2000);x=np.tanh(x*fd*1.05)*.93
    o=wave.open(str(D/'aud'/f'mix_{k}.wav'),'wb');o.setparams((1,2,SR,N,'NONE',''));o.writeframes((x*32767).astype(np.int16).tobytes());o.close()
print('som ok')
