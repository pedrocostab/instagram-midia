"""python3 render.py <bicho> still t1,t2,...  |  film [parte/total] [segundo inicial]  (quadros -> <bicho>/v_<parte>.mp4)"""
import sys,json,base64,io,subprocess,threading,functools,http.server,time
from pathlib import Path
from playwright.sync_api import sync_playwright
RZ=Path(__file__).resolve().parents[1];b,modo=sys.argv[1:3];D=Path(__file__).parent/b
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(RZ)));threading.Thread(target=s.serve_forever,daemon=True).start()
T=json.loads((D/'tempos.json').read_text())[b];FPS=30
with sync_playwright() as p:
    br=p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]);pg=br.new_page()
    pg.on('pageerror',lambda e:print('ERRO',e,flush=True));pg.on('console',lambda m:print('log',m.text[:600],flush=True) if m.type in('error','log') else None)
    pg.goto(f'http://127.0.0.1:{s.server_port}/bicho/index.html?{b}');pg.wait_for_function('window.pronto',timeout=60000);pg.evaluate('T=>iniciar(T)',T)
    q=lambda t:base64.b64decode(pg.evaluate('t=>quadro(t)',t).split(',')[1])
    if modo=='still':
        from PIL import Image,ImageDraw
        ts=[float(x) for x in sys.argv[3].split(',')];n=len(ts);c=min(n,8);o=Image.new('RGB',(c*250,-(-n//c)*444));z=time.time()
        for i,t in enumerate(ts):
            im=Image.open(io.BytesIO(q(t)));
            if n==1:im.save('/tmp/b1.jpg')
            im=im.resize((250,444));d=ImageDraw.Draw(im);d.text((5,5),f'{t:.1f}',fill=(255,255,0));o.paste(im,(i%c*250,i//c*444))
        o.save('/tmp/b.jpg',quality=88);print('s/quadro',round((time.time()-z)/n,2))
    else:
        k,n=map(int,(sys.argv[3] if len(sys.argv)>3 else '1/1').split('/'));N=int(T['dur']*FPS);i0=int(float(sys.argv[4])*FPS) if len(sys.argv)>4 else 0;a,z=i0+(N-i0)*(k-1)//n,i0+(N-i0)*k//n
        pre='f' if i0 else 'v';out=D/f'{pre}_{k}.mp4';tmp=D/f'{pre}_{k}_tmp.mp4'
        pg.evaluate('window.DUPLO=1');f2=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','30000',str(D/f's_{k}.mp4')],stdin=subprocess.PIPE);f=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-video_track_timescale','30000',str(tmp)],stdin=subprocess.PIPE)
        for i in range(a,z):
            f.stdin.write(q(i/FPS));f2.stdin.write(base64.b64decode(pg.evaluate('SEM').split(',')[1]))
            if i%60==0:print(k,i,z,time.strftime('%T'),flush=True)
        f.stdin.close();f.wait();f2.stdin.close();f2.wait();tmp.rename(out);print('ok',k,flush=True)
    br.close()
