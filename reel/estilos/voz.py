"""Narração por fala com o tempo de cada palavra: python3 voz.py <pasta com roteiros.json> [id ...]"""
import asyncio,ssl,json,edge_tts,subprocess,sys,time,os
from pathlib import Path
import edge_tts.communicate as C
CA='/root/.ccr/ca-bundle.crt'
if os.path.exists(CA):C.SSL_CTX=C._SSL_CTX=ssl.create_default_context(cafile=CA)
V={"bicho":("pt-BR-AntonioNeural","+14%"),"mercado":("pt-BR-AntonioNeural","+20%"),"agents":("pt-BR-ThalitaMultilingualNeural","+15%"),"unbroken":("en-US-AndrewMultilingualNeural","+12%")}
D=Path(sys.argv[1]);R=json.loads((D/'roteiros.json').read_text());A=D/'aud';A.mkdir(exist_ok=True)
async def f(v,r,t,p):
    w=[]
    with open(p,'wb') as o:
        async for c in edge_tts.Communicate(t,v,rate=r,boundary="WordBoundary").stream():
            if c['type']=='audio':o.write(c['data'])
            elif c['type']=='WordBoundary':w.append([c['text'],c['offset']/1e7,(c['offset']+c['duration'])/1e7])
    assert w;return w
def tenta(*a):
    for n in range(8):
        try:return asyncio.run(asyncio.wait_for(f(*a),25))
        except Exception:
            if n==7:raise
            time.sleep(3+n*4)
tp=D/'tempos.json';out=json.loads(tp.read_text()) if tp.exists() else {}
for k in (sys.argv[2:] or R):
    t=.03;cues=[];words=[];P=[];v,r=V[R[k]['perfil']]
    for i,x in enumerate(R[k]['falas']):
        p=str(A/f'{k}_{i}.mp3');w=tenta(v,r,x,p);d=w[-1][2]+.10;s0=max(0,w[0][1]-.03)
        cues.append(round(t,3));words+=[[a,round(t+b-s0,3),round(t+c-s0,3),i] for a,b,c in w];P.append((p,s0,d,t));t+=d-s0+.13
    dur=round(t+.12,2);out[k]={"cues":cues,"words":words,"dur":dur};inp=[];fl=[]
    for i,(p,s0,d,at) in enumerate(P):inp+=['-i',p];fl.append(f"[{i}]atrim={s0}:{d},asetpts=PTS-STARTPTS,aresample=48000,adelay={int(at*1000)}:all=1[a{i}]")
    subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fl)+';'+''.join(f'[a{i}]' for i in range(len(P)))+f'amix={len(P)}:normalize=0,apad=whole_dur={dur},atrim=0:{dur}[o]','-map','[o]','-ac','1',str(A/f'{k}.wav')],check=True)
    tp.write_text(json.dumps(out,ensure_ascii=False));print(k,dur,cues);print('   ',' '.join(f"{a[0]}@{a[1]:.1f}" for a in words))
