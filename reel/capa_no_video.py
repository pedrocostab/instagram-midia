"""Põe a capa como os 0,2 s finais do vídeo (o Buffer só aceita como capa um QUADRO do vídeo): python3 capa_no_video.py <video.mp4> <capa.png> <saida.mp4>
Imprime o thumbnailOffset (ms) a usar no Buffer e confere que o quadro nesse ponto é a capa."""
import sys,subprocess as S,io,json
from pathlib import Path
from PIL import Image,ImageChops,ImageStat
v,c,o=sys.argv[1:4];assert not Path(o).exists(),'não sobrescrever: use um nome novo'
d=float(json.loads(S.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','json',v]))['streams'][0]['duration'])
S.run(['ffmpeg','-v','error','-y','-i',v,'-loop','1','-framerate','30','-t','0.2','-i',c,'-filter_complex','[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]scale=1080:1920,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v];[0:a]apad=pad_dur=0.2[s]','-map','[v]','-map','[s]','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-force_key_frames',f'{d:.3f}','-c:a','aac','-b:a','192k','-t',f'{d+.2:.3f}','-movflags','+faststart',o],check=True)
ms=int((d+.1)*1000);im=Image.open(io.BytesIO(S.check_output(['ffmpeg','-v','error','-ss',str(ms/1000),'-i',o,'-frames:v','1','-f','image2pipe','-c:v','png','-']))).convert('RGB')
e=sum(ImageStat.Stat(ImageChops.difference(im,Image.open(c).convert('RGB').resize(im.size))).mean)/3;assert e<6,f'o quadro {ms} ms não é a capa (erro {e:.1f})';print('thumbnailOffset',ms,'erro',round(e,2),o,round(Path(o).stat().st_size/1e6,1),'MB')
