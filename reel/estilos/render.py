"""python3 render.py <pasta> still id,id 0,3,6   |   python3 render.py <pasta> film id,id
<pasta> tem roteiros.json, tempos.json (voz.py) e cenas.js. still grava /tmp/st.jpg com a zona segura; film grava <pasta>/v_<id>.mp4"""
import sys,base64,subprocess,threading,http.server,functools,os,json,io
from pathlib import Path
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[2];D=Path(sys.argv[1]).resolve();modo=sys.argv[2];est=sys.argv[3].split(',')
if not (RZ/'reel/estilos/node_modules').exists():subprocess.run(['npm','i','--silent'],cwd=RZ/'reel/estilos',check=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(RZ)));threading.Thread(target=srv.serve_forever,daemon=True).start()
B=f'http://127.0.0.1:{srv.server_address[1]}';TJ=json.loads((D/'tempos.json').read_text())
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.on('pageerror',lambda e:print('ERRO',e));pg.on('console',lambda m:print('CONSOLE',m.text) if m.type=='error' else None);pg.goto(B+'/reel/estilos/index.html')
    pg.evaluate('([s,t])=>carrega(s,t)',[f'/{D.relative_to(RZ)}/cenas.js',TJ])
    q=lambda s,t:base64.b64decode(pg.evaluate('([s,t])=>quadro(s,t)',[s,t]))
    if modo=='still':
        from PIL import Image,ImageDraw
        n=9;linhas=[]
        for s in est:
            C=TJ[s]['cues']+[TJ[s]['dur']];ts=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else [0]+[C[i+1]-.25 for i in range(len(C)-1)]
            for t in ts:pass
            linhas.append((s,ts))
        m=max(len(x[1]) for x in linhas);o=Image.new('RGB',(240*m,427*len(est)))
        for j,(s,ts) in enumerate(linhas):
            for i,t in enumerate(ts):
                im=Image.open(io.BytesIO(q(s,t))).resize((240,427));d=ImageDraw.Draw(im);d.rectangle((40,43,200,343),outline=(255,0,0));o.paste(im,(i*240,j*427))
        o.save('/tmp/st.jpg',quality=90)
    else:
        for s in est:
            f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',str(D/f'v_{s}.tmp.mp4')],stdin=subprocess.PIPE)
            for n in range(int(round(TJ[s]['dur']*30))):f.stdin.write(q(s,n/30))
            f.stdin.close();assert f.wait()==0;os.rename(D/f'v_{s}.tmp.mp4',D/f'v_{s}.mp4');print('ok',s,flush=True)
