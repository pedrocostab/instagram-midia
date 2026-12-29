import sys,json,base64,threading,functools,http.server,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[2];D=Path(__file__).parent
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(RZ)));threading.Thread(target=s.serve_forever,daemon=True).start()
T=json.loads((D/'tempos.json').read_text())['perfil_coisas'];L=[('roxo',['#a06bff','#4a1fb8']),('coral',['#ff8a6a','#d92f2a'])]
with sync_playwright() as p:
    br=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=br.new_page();pg.on('console',lambda m:print(m.text[:400]) if m.type=='error' else 0);pg.on('pageerror',lambda e:print('ERR',str(e)[:500]))
    pg.goto(f'http://127.0.0.1:{s.server_port}/bicho/index.html?perfil_coisas');pg.wait_for_function('window.pronto',timeout=60000);pg.evaluate('T=>iniciar(T)',T)
    for n,cor in L:
        pg.reload();pg.wait_for_function('window.pronto');pg.evaluate('T=>iniciar(T)',T)
        try:(D/f'{n}.png').write_bytes(base64.b64decode(pg.evaluate('n=>estilo(n)',cor).split(',')[1]));print('ok',n)
        except Exception as e:print('FALHOU',n,str(e)[:600])
    br.close()
