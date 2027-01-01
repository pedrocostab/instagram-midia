"""Voz + trilha suave, SEM efeitos (dica 2): python3 musica.py <pasta> [id ...]  ->  aud/mix_<id>.wav. Acordes fecham no loop."""
import numpy as np,wave,json,sys
from pathlib import Path
SR=48000;D=Path(sys.argv[1]);R=json.loads((D/'roteiros.json').read_text());TJ=json.loads((D/'tempos.json').read_text())
# perfil: acordes (baixo + notas), batidas por acorde, brilho, bumbo, arpejo
S={'bicho':([[48,55,60,64,67],[41,57,60,65,69],[45,57,60,64,72],[43,55,59,62,67]],1.0,.55,2),'agents':([[45,57,60,64,71],[41,57,60,64,67],[48,55,59,64,67],[43,55,59,62,69]],.9,.5,1),
   'mercado':([[48,55,60,64,67],[45,57,60,64,69],[41,53,57,60,69],[43,55,59,62,67]],1.1,.5,2),
   'unbroken':([[38,53,57,62,65],[34,53,58,62,65],[41,53,57,60,65],[36,52,55,60,67]],.45,.22,0)}
f=lambda k:440*2**((k-69)/12)
def ep(k,d,g,br):
    t=np.arange(int(d*SR))/SR;return g*np.sin(2*np.pi*f(k)*t+br*np.exp(-t*5)*np.sin(4*np.pi*f(k)*t))*np.minimum(1,t/.02)*np.exp(-t*(1.1 if br>.5 else .6))*np.minimum(1,(d-t)/.2)
for k in (sys.argv[2:] or R):
    T=TJ[k];N=int(T['dur']*SR);M=np.zeros(N+SR*8);CH,br,bu,ar=S[R[k]['perfil']]
    a=wave.open(str(D/'aud'/f'{k}.wav'));v=np.frombuffer(a.readframes(-1),np.int16)/32768;v=np.pad(v,(0,max(0,N-len(v))))[:N]
    nb=(32 if ar else 24) if T['dur']<35 else 4*round(T['dur']/2.4);B=T['dur']/nb
    for i in range(nb):
        C=CH[(i//4)%4];t=i*B
        if i%4==0:
            for j,n in enumerate(C):x=ep(n,B*4.2,.5 if j==0 else .26,br);o=int((t+j*(.018 if ar else .05))*SR);M[o:o+len(x)]+=x
        if ar or i%2:
            for h in range(max(1,ar)):x=ep(C[1+[0,2,3,1][(i+h*2)%4]]+12,B*1.6,.13 if ar else .1,br);o=int((t+B*(.5 if ar<2 else .5*h+.25))*SR);M[o:o+len(x)]+=x
        if i%2==0:
            n=int(.25*SR);u=np.arange(n)/SR;M[int(t*SR):int(t*SR)+n]+=bu*np.sin(2*np.pi*(52*u+.9*(1-np.exp(-u/.05))))*np.exp(-u*16)
    M=M[:N];M/=abs(M).max();e=np.convolve(abs(v),np.ones(9600)/9600,'same');x=v/abs(v).max()*.85+M*.2*(1-.45*np.clip(e/.05,0,1));x[-3000:]*=np.linspace(1,0,3000)
    n_='mix'
    if __import__('os').environ.get('SEMVOZ'):x=M*.62;x[-3000:]*=np.linspace(1,0,3000);n_='so_musica'
    o=wave.open(str(D/'aud'/f'{n_}_{k}.wav'),'wb');o.setparams((1,2,SR,N,'NONE',''));o.writeframes((np.tanh(x)*32767).astype(np.int16).tobytes());o.close();print('musica',k)
