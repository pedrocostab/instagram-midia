"""Capa de colagem com título grande, na faixa que aparece na grade: python3 capa.py <pasta> <id> <segundo> "LINHA 1" "LINHA 2" <saida.png> [claro]"""
import sys,json,base64,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[2];D=Path(sys.argv[1]).resolve();k,t,a,b,out=sys.argv[2:7];claro=len(sys.argv)>7
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=str(RZ)));threading.Thread(target=s.serve_forever,daemon=True).start()
JS='''([k,t,a,b,cl])=>{window.CAPA=1;quadro(k,t);c.setTransform(1,0,0,1,0,0);c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';const z=(s,m,q)=>{c.font=`${q}px "Special Elite"`;const w=c.measureText(s).width;if(w>m)q*=m/w;c.font=`${q}px "Special Elite"`;return q};
const cor=cl?'#15110E':'#EFE4CB',z1=z(a,680,150);c.fillStyle=c.strokeStyle=cor;c.lineWidth=5;c.fillText(a,540,365);c.strokeText(a,540,365);const z2=z(b,620,150),w=c.measureText(b).width+70,h=z2*1.5;c.fillStyle='#0E8F48';c.beginPath();for(let i=0;i<=10;i++)c.lineTo(540-w/2+w*i/10,525-h/2+rnd(i)*10);for(let i=10;i>=0;i--)c.lineTo(540-w/2+w*i/10,525+h/2-rnd(i+20)*10);c.fill();c.fillStyle=c.strokeStyle='#fff';c.fillText(b,540,531);c.strokeText(b,540,531);return cv.toDataURL('image/png').slice(22)}'''
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page();pg.on('pageerror',lambda e:print('ERRO',e));pg.goto(f'http://127.0.0.1:{s.server_address[1]}/reel/estilos/index.html');pg.evaluate('([s,t])=>carrega(s,t)',[f'/{D.relative_to(RZ)}/cenas.js',json.loads((D/'tempos.json').read_text())]);Path(out).write_bytes(base64.b64decode(pg.evaluate(JS,[k,float(t),a,b,claro])));br.close()
