import sys, time, threading, http.server, functools
from playwright.sync_api import sync_playwright
root='/home/claude/papel-tulipa'; W,H=720,1280; FPS=30; DUR=34.69
A,B=int(sys.argv[1]),int(sys.argv[2])
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0), functools.partial(Q, directory=root)); threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':W,'height':H})
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?size={W}x{H}')
    while not pg.evaluate('window.__papercraft && window.__papercraft.ready'): time.sleep(1)
    pg.evaluate(f'window.__papercraft.restart(); window.__papercraft.step({A+1}/30,30)')
    n=min(B,int(round(DUR*FPS))); t=time.time()
    for i in range(A,n):
        if i>A: pg.evaluate('window.__papercraft.step(1/30,30)')
        pg.screenshot(path=f'/tmp/frames/f{i:05d}.jpg', type='jpeg', quality=92, timeout=120000)
        if i%100==0: print(i, round(time.time()-t), flush=True)
    print('fim', n, round(time.time()-t), flush=True)
    b.close()
