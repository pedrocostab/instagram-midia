import sys,json,base64,io,threading,functools,http.server
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[2]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def fotos(ops):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(RZ)));threading.Thread(target=s.serve_forever,daemon=True).start()
    T=json.loads((RZ/'bicho/polvo/tempos.json').read_text())['polvo'];r=[]
    with sync_playwright() as p:
        br=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=br.new_page()
        pg.on('pageerror',lambda e:print('ERRO',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' else None)
        pg.goto(f'http://127.0.0.1:{s.server_port}/bicho/perfil.html');pg.wait_for_function('window.pronto',timeout=60000);pg.evaluate('T=>iniciar(T)',T)
        for o in ops:r.append(Image.open(io.BytesIO(base64.b64decode(pg.evaluate('o=>foto(o)',o).split(',')[1]))).convert('RGBA'))
        br.close()
    return r
