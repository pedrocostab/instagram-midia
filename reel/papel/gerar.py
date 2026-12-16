#!/usr/bin/env python3
"""Reels em papel recortado: um vídeo por post narrado, no estilo papercraft.

Uso: python3 reel/papel/gerar.py semanas/2026-12-14 [--so perfil:data ...] [--fps 30] [--tam 720x1280] [--procs 2]

Para cada post: lê a cena do conteudo.json, os tempos de reel/projetos/<perfil>-<data>/video.json e as palavras de
legendas.json (gerados por reel/reel.py, que também fez a narração), monta reel/papel/motor/spec.json, renderiza o
mundo de papel quadro a quadro (Chromium + WebGL por software, N processos em paralelo), queima gancho + legenda
karaokê (ASS) e usa o áudio do Reels narrado. Saída: reels/<data>/<pasta>-<slug>-papel.mp4 (+ -capa.png) e o campo
"video_papel" no semanas/<semana>/reels.json.
"""
import argparse, functools, http.server, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
MOTOR = AQUI / "motor"
PASTA = {"mercado": "mercadodeformafacil", "agents": "agentscreation", "unbroken": "unbrokenmindset"}
HANDLE = {"mercado": "@mercadodeformafacil", "agents": "@agentscreation", "unbroken": "@unbrokenmindset.co"}
ICONE = {"mercado": "📈", "agents": "🤖", "unbroken": "🔥"}
AVISO = {"mercado": "Conteúdo educativo. Não é recomendação de investimento."}
COR_ATIVA = {"mercado": "&H8FE32D&", "agents": "&HB8A726&", "unbroken": "&H3AA2D9&"}   # BGR


def slug(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]


def garante_three():
    nm = MOTOR / "node_modules" / "three" / "build" / "three.module.js"
    if not nm.exists():
        if (MOTOR / "node_modules").is_symlink():
            (MOTOR / "node_modules").unlink()
        subprocess.run(["npm", "i", "-s", "--prefix", str(MOTOR), "three@0.187.0"], check=True)


def servidor(root):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def render_parte(spec_nome, a, b, w, h, fps, pasta_frames, porta):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(headless=True, args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = br.new_page(viewport={"width": w, "height": h})
        erros = []
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.goto(f"http://127.0.0.1:{porta}/index.html?size={w}x{h}&spec={spec_nome}")
        t0 = time.time()
        while not pg.evaluate("window.__papercraft && window.__papercraft.ready"):
            if erros or time.time() - t0 > 400:
                raise SystemExit(f"página falhou: {erros}")
            time.sleep(1)
        pg.evaluate(f"window.__papercraft.restart(); window.__papercraft.step({a + 1}/{fps},{fps})")
        for i in range(a, b):
            if i > a:
                pg.evaluate(f"window.__papercraft.step(1/{fps},{fps})")
            pg.screenshot(path=str(pasta_frames / f"f{i:05d}.jpg"), type="jpeg", quality=92, timeout=180000)
        br.close()


# zona segura do Reels (1080x1920): nada importante fora de x 180–900 e y 195–1545
# (o Instagram cobre o topo, as laterais com botões e a faixa de baixo com legenda/perfil)
SEG = {"x0": 180, "x1": 900, "y0": 195, "y1": 1545}
FONTE = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"


def _larg(txt, tam):
    from PIL import ImageFont
    return ImageFont.truetype(FONTE, tam).getlength(txt)


def _cabe(txt, tam, maxw):
    """maior tamanho de fonte <= tam em que txt cabe em maxw pixels"""
    while tam > 30 and _larg(txt, tam) > maxw:
        tam -= 2
    return tam


def ass(palavras, gancho, fim_gancho, perfil, dest):
    def ts(t):
        return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    larg = SEG["x1"] - SEG["x0"] - 60          # 660 px úteis (sobra para a caixa/contorno)
    linhas = [re.sub(r"\s*[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]+\s*", " ", x).strip().upper() for x in gancho.split("|")]
    tg = min(_cabe(l, 74, larg - 40) for l in linhas)
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 2", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           f"Style: Gancho,Poppins,{tg},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,3,16,0,8,{SEG['x0']},{1080 - SEG['x1']},{SEG['y0'] + 40},1",
           "Style: Leg,Poppins,92,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,1,0,0,0,100,100,0,0,1,7,4,5,0,0,0,1", "",
           "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
           f"Dialogue: 0,{ts(0)},{ts(fim_gancho)},Gancho,,0,0,0,," + "\\N".join(linhas)]
    grupos, cur = [], []
    for w in palavras:
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[.,!?:;]$", w["w"]) or _larg(" ".join(x["w"].upper() for x in cur), 92) > larg:
            if len(cur) > 1 and _larg(" ".join(x["w"].upper() for x in cur), 92) > larg:
                grupos.append(cur[:-1]); cur = [cur[-1]]
            else:
                grupos.append(cur); cur = []
    if cur:
        grupos.append(cur)
    for gi, g in enumerate(grupos):
        fim_g = grupos[gi + 1][0]["s"] if gi + 1 < len(grupos) else g[-1]["e"] + 0.6
        tam = _cabe(" ".join(x["w"].upper() for x in g), 92, larg)
        for k, w in enumerate(g):
            s = w["s"]; e = g[k + 1]["s"] if k + 1 < len(g) else min(fim_g, w["e"] + 0.5)
            if e <= s:
                continue
            txt = " ".join((("{\\c" + COR_ATIVA[perfil] + "}" + x["w"].upper() + "{\\c&HFFFFFF&}") if j == k else x["w"].upper()) for j, x in enumerate(g))
            out.append(f"Dialogue: 1,{ts(s)},{ts(e)},Leg,,0,0,0,,{{\\pos(540,1340)\\fs{tam}}}" + txt)
    Path(dest).write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("semana"); ap.add_argument("--so", nargs="*"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--tam", default="720x1280"); ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    w, h = map(int, a.tam.split("x"))
    sem = RAIZ / a.semana
    conteudo = json.loads((sem / "conteudo.json").read_text(encoding="utf-8"))
    garante_three()
    porta = servidor(MOTOR)
    for post in conteudo["posts"]:
        chave = f"{post['perfil']}:{post['data']}"
        if a.so and chave not in a.so:
            continue
        perfil, data = post["perfil"], post["data"]
        proj = RAIZ / "reel" / "projetos" / f"{perfil}-{data}"
        v = json.loads((proj / "video.json").read_text(encoding="utf-8"))
        T = [c["inicio"] for c in v["cenas"]] + [v["duracao"]]
        man = json.loads((sem / "reels.json").read_text(encoding="utf-8"))
        item = next(r for r in man["posts"] if r["perfil"] == perfil and r["data"] == data)
        audio_src = RAIZ / item["video"].split("/main/", 1)[1]
        spec = {"perfil": perfil, "tema": post["tema"], "handle": HANDLE[perfil], "icone": ICONE[perfil], "aviso": AVISO.get(perfil),
                "T": T, "seed": abs(hash(chave)) % 10000, "cenas": post["cenas"]}
        spec_nome = f"spec-{perfil}-{data}.json"
        (MOTOR / spec_nome).write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
        frames = Path(f"/tmp/papel-frames-{perfil}-{data}"); shutil.rmtree(frames, ignore_errors=True); frames.mkdir()
        n = int(round(v["duracao"] * a.fps)); t0 = time.time()
        print(f"→ {chave}  {v['duracao']:.1f}s  {n} quadros", flush=True)
        import multiprocessing as mp
        cortes = [round(n * k / a.procs) for k in range(a.procs + 1)]
        ps = [mp.Process(target=render_parte, args=(spec_nome, cortes[k], cortes[k + 1], w, h, a.fps, frames, porta)) for k in range(a.procs)]
        [p.start() for p in ps]; [p.join() for p in ps]
        if len(list(frames.glob("*.jpg"))) < n:
            print("   ERRO: faltam quadros", flush=True); continue
        ass_path = f"/tmp/papel-{perfil}-{data}.ass"
        ass(json.loads((proj / "legendas.json").read_text(encoding="utf-8")), post["gancho"], T[-2], perfil, ass_path)
        nome = f"{PASTA[perfil]}-{slug(post['tema'])}-papel"
        destdir = RAIZ / "reels" / data; destdir.mkdir(parents=True, exist_ok=True)
        k = 1
        while (destdir / f"{nome}{'' if k == 1 else f'-v{k}'}.mp4").exists():
            k += 1
        nome = f"{nome}{'' if k == 1 else f'-v{k}'}"
        out = destdir / f"{nome}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", str(frames / "f%05d.jpg"), "-i", str(audio_src),
                        "-map", "0:v", "-map", "1:a", "-vf", f"scale=1080:1920:flags=lanczos,ass={ass_path}:fontsdir=/usr/share/fonts/truetype/google-fonts",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-profile:v", "high",
                        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.5", "-i", str(out), "-frames:v", "1", str(destdir / f"{nome}-capa.png")], check=True)
        man = json.loads((sem / "reels.json").read_text(encoding="utf-8"))   # relê (processos em paralelo)
        for r in man["posts"]:
            if r["perfil"] == perfil and r["data"] == data:
                r["video_papel"] = f"https://raw.githubusercontent.com/pedrocostab/instagram-midia/main/reels/{data}/{nome}.mp4"
        (sem / "reels.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        shutil.rmtree(frames, ignore_errors=True)
        print(f"   ok: {out.relative_to(RAIZ)}  ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
