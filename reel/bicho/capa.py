"""python3 capa.py <bicho> <segundo> "LINHA DE CIMA" "LINHA DE BAIXO" <saida.png>  (quadro sem legenda + 2 linhas na zona segura)"""
import sys,json,base64,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[1];b,t,l1,l2,out=sys.argv[1:6]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(RZ)));threading.Thread(target=s.serve_forever,daemon=True).start()
T=json.loads((Path(__file__).parent/b/'tempos.json').read_text())[b]
JS='''async([t,a,b])=>{window.CAPA=1;const u=quadro(t),i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=1080;c.height=1920;const x=c.getContext('2d');x.drawImage(i,0,0);x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';
const cabe=(s,m,z)=>{x.font=`900 ${z}px Mont`;const w=x.measureText(s).width;if(w>m)z*=m/w;x.font=`900 ${z}px Mont`;return z};let z=cabe(a,670,150);x.lineWidth=z*.26;x.strokeStyle='#0b0b0d';x.strokeText(a,540,1240);x.fillStyle='#fff';x.fillText(a,540,1240);x.beginPath();x.roundRect(195,1330,690,160,24);x.fillStyle='#FFD91F';x.fill();x.lineWidth=9;x.stroke();cabe(b,610,110);x.fillStyle='#0b0b0d';x.fillText(b,540,1415);return c.toDataURL('image/png')}'''
with sync_playwright() as p:
    br=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=br.new_page();pg.goto(f'http://127.0.0.1:{s.server_port}/bicho/index.html?{b}');pg.wait_for_function('window.pronto',timeout=60000);pg.evaluate('T=>iniciar(T)',T)
    Path(out).write_bytes(base64.b64decode(pg.evaluate(JS,[float(t),l1,l2]).split(',')[1]));br.close()
