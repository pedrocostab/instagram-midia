"""Junta vídeo+som, grava reels/<data>/<perfil>-<slug>.mp4 e -capa.png: python3 final.py <pasta> [id ...]"""
import sys,json,subprocess
from pathlib import Path
RZ=Path(__file__).resolve().parents[2];D=Path(sys.argv[1]).resolve();R=json.loads((D/'roteiros.json').read_text());T=json.loads((D/'tempos.json').read_text())
PF={'mercado':'mercadodeformafacil','agents':'agentscreation','unbroken':'unbrokenmindset'}
for k in (sys.argv[2:] or R):
    r=R[k];o=RZ/'reels'/r['data'];o.mkdir(parents=True,exist_ok=True);base=f"{PF[r['perfil']]}-{r['slug']}";f=o/f'{base}.mp4';n=2
    while f.exists():f=o/f'{base}-v{n}.mp4';n+=1        # nunca sobrescrever (cache do GitHub)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(D/f'v_{k}.mp4'),'-i',str(D/'aud'/f'mix_{k}.wav'),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(f)],check=True)
    capa=r.get('capa_ms') or int((T[k]['cues'][1]-.3)*1000);subprocess.run(['ffmpeg','-v','error','-y','-ss',str(capa/1000),'-i',str(f),'-frames:v','1',str(f)[:-4]+'-capa.png'],check=True)
    r['capa_ms']=capa;r['url']=f"https://raw.githubusercontent.com/pedrocostab/instagram-midia/main/{f.relative_to(RZ)}";print(k,f.name,round(f.stat().st_size/1e6,1),'MB capa',capa)
(D/'roteiros.json').write_text(json.dumps(R,ensure_ascii=False,indent=1))
