#!/usr/bin/env python3
"""Monta e renderiza o vídeo de um projeto.

  python3 engine/render.py projetos/<nome>              -> build/video.mp4 (final)
  python3 engine/render.py projetos/<nome> --preview    -> build/index.html (abra no Chrome e clique para tocar)
  python3 engine/render.py projetos/<nome> --quadros    -> build/quadros.png (3 quadros por cena, p/ revisão)
  python3 engine/render.py projetos/<nome> --cena c03   -> renderiza só uma cena (rápido para ajustes)
  opções: --fps 30  --rapido (fps 15, para conferir ritmo)

Requisitos: playwright (chromium) e ffmpeg.
"""
import argparse, json, os, re, shutil, subprocess, sys
from html import escape as html_esc
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
PLAYER = """
<div id="play" style="position:fixed;inset:0;display:grid;place-items:center;background:rgba(0,0,0,.55);
 color:#fff;font:700 28px system-ui;cursor:pointer;z-index:99">▶ clique para tocar (espaço pausa, ← → navega)</div>
<script>
(function(){
  if (location.search.includes('render')) { document.getElementById('play').remove(); return; }
  const palco=document.getElementById('palco');
  const ajusta=()=>{const k=Math.min(innerWidth/1080,innerHeight/1920);
    palco.style.transformOrigin='0 0';palco.style.transform=`scale(${k})`;
    palco.style.position='absolute';palco.style.left=((innerWidth-1080*k)/2)+'px';};
  ajusta(); addEventListener('resize',ajusta);
  const audio=document.getElementById('narracao'); const D=window.__duracao;
  let t0=null, off=0, tocando=false;
  const agora=()=>audio&&!audio.paused?audio.currentTime:(tocando?off+(performance.now()-t0)/1000:off);
  function loop(){ const t=agora(); window.__seek(Math.min(t,D-0.001)); if(t>=D){tocando=false;off=0;if(audio)audio.pause();const m=document.getElementById('trilha');if(m)m.pause();}
    if(tocando) requestAnimationFrame(loop);}
  const tri=document.getElementById('trilha'); if(tri) tri.volume=+tri.dataset.volume;
  function toca(){ tocando=true; t0=performance.now(); if(audio){audio.currentTime=off;audio.play();}
    if(tri){tri.currentTime=+tri.dataset.inicio+off;tri.play();} loop(); }
  function pausa(){ off=agora(); tocando=false; if(audio)audio.pause(); if(tri)tri.pause(); }
  document.getElementById('play').onclick=e=>{e.target.remove();window.__pronto.then(toca);};
  addEventListener('keydown',e=>{ if(e.code==='Space'){tocando?pausa():toca();}
    if(e.code==='ArrowRight'||e.code==='ArrowLeft'){const was=tocando;pausa();off=Math.max(0,off+(e.code==='ArrowRight'?2:-2));
      window.__seek(off); if(was)toca();}});
})();
</script>"""


def compoe(proj: Path, video: dict, so_cena=None) -> Path:
    build = proj / "build"
    build.mkdir(exist_ok=True)
    css = (RAIZ / "estilo" / "marca.css").read_text(encoding="utf-8")
    # fontes por caminho absoluto: o projeto pode morar em qualquer pasta
    css = css.replace("../../../estilo/fontes/", (RAIZ / "estilo" / "fontes").as_uri() + "/")
    extra = proj / "estilo.css"  # ajustes de marca só deste vídeo (opcional)
    if extra.exists():
        css += "\n/* estilo.css do projeto */\n" + extra.read_text(encoding="utf-8")
    runtime = (AQUI / "runtime.js").read_text(encoding="utf-8")
    legendas = json.loads((proj / "legendas.json").read_text(encoding="utf-8")) if (proj / "legendas.json").exists() else []
    cfg_leg = video.get("legenda", {"ativa": True})
    if not cfg_leg.get("ativa", True):
        legendas = []
    partes, faltando = [], []
    for c in video["cenas"]:
        arq = proj / c["arquivo"]
        if not arq.exists():
            faltando.append(c["id"])
            html = f'<section class="cena escuro"><div class="texto">{c["id"]}: cena ainda não animada</div><div class="pequeno">{c.get("visual","")}</div></section>'
        else:
            html = arq.read_text(encoding="utf-8").strip()
        # caminhos de mídia relativos ao projeto → relativos ao build/
        html = re.sub(r'((?:src|href)=["\']|url\(["\']?)(assets|personagens)/', r"\1../\2/", html)
        if not re.search(r"<section[^>]*class=\"[^\"]*cena", html):
            html = f'<section class="cena">{html}</section>'
        attrs = (f' id="{c["id"]}" data-inicio="{c["inicio"]}" data-fim="{c["fim"]}"'
                 f" data-palavras='{json.dumps(c.get('palavras', []), ensure_ascii=False).replace(chr(39), '&#39;')}'")
        html = re.sub(r"<section", "<section" + attrs, html, count=1)
        partes.append(html)
    if faltando:
        print(f"Aviso: cenas sem arquivo: {', '.join(faltando)} (aparecem como placeholder)")
    gancho_tag = ""
    g = video.get("gancho")
    if g:
        g = g if isinstance(g, dict) else {"texto": g}
        linhas = "".join(f"<span>{html_esc(l)}</span>" for l in g["texto"].split("|"))
        ate = f' data-ate="{g["ate"]}"' if g.get("ate") not in (None, "fim") else ""
        longo = ' class="longo"' if g["texto"].count("|") >= 2 else ""
        gancho_tag = f'<div id="gancho"{ate}{longo}>{linhas}</div>'
    audio_tag = ""
    if video.get("audio"):
        audio_tag = f'<audio id="narracao" src="../{video["audio"]}" preload="auto"></audio>'
    tri = acha_trilha(proj, video)
    if tri:  # no preview a trilha toca baixinho junto (sem ducking; o MP4 final tem a mixagem completa)
        rel = os.path.relpath(tri["arquivo"], proj / "build")
        audio_tag += (f'<audio id="trilha" src="{rel}" preload="auto" data-inicio="{tri["inicio"]}" '
                      f'data-volume="{min(1, tri["volume"] * (0.7 if video.get("audio") else 1))}"></audio>')
    doc = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>{video.get('titulo','vídeo')}</title><style>{css}</style></head><body>
<div id="palco" class="{('com-gancho' + (' gancho-longo' if str((video.get('gancho') or {}).get('texto', video.get('gancho')) if isinstance(video.get('gancho'), dict) else video.get('gancho') or '').count('|') >= 2 else '')) if video.get('gancho') else ''}">
{chr(10).join(partes)}
<div id="legenda"></div>
{gancho_tag}
</div>
{audio_tag}
<script>window.__legendas={json.dumps(legendas, ensure_ascii=False)};
window.__legendaCfg={json.dumps(cfg_leg)};window.__duracao={video['duracao']};</script>
<script>{runtime}</script>
{PLAYER}
</body></html>"""
    out = build / "index.html"
    out.write_text(doc, encoding="utf-8")
    return out


def abre(pw, index: Path):
    nav = pw.chromium.launch(args=["--font-render-hinting=none"])
    pag = nav.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    avisos = []
    pag.on("console", lambda m: avisos.append(m.text) if m.type in ("warning", "error") else None)
    pag.on("pageerror", lambda e: avisos.append("ERRO JS: " + str(e)))
    pag.goto(index.as_uri() + "?render")
    pag.evaluate("document.getElementById('play')?.remove()")
    pag.evaluate("window.__pronto")
    return nav, pag, avisos


def quadros(proj, video, index):
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageDraw, ImageFont
    cenas = video["cenas"]
    W, H, col = 270, 480, 3
    folha = Image.new("RGB", (W * col + 40 * 2 + 20 * (col - 1) + 260, (H + 70) * len(cenas) + 40), "#111")
    try:
        fonte = ImageFont.truetype(str(RAIZ / "estilo/fontes/Poppins-Medium.ttf"), 22)
    except Exception:
        fonte = ImageFont.load_default()
    d = ImageDraw.Draw(folha)
    with sync_playwright() as pw:
        nav, pag, avisos = abre(pw, index)
        for i, c in enumerate(cenas):
            y = 40 + i * (H + 70)
            d.text((40, y), f"{c['id']}  {c['inicio']:.1f}–{c['fim']:.1f}s", fill="#fff", font=fonte)
            d.text((40, y + 30), c["nome"][:22], fill="#aaa", font=fonte)
            for k, frac in enumerate((0.15, 0.55, 0.95)):
                t = c["inicio"] + (c["fim"] - c["inicio"]) * frac
                pag.evaluate(f"window.__seek({t})")
                tmp = proj / "build" / "_q.png"
                pag.screenshot(path=str(tmp))
                im = Image.open(tmp).resize((W, H), Image.LANCZOS)
                x = 260 + 40 + k * (W + 20)
                folha.paste(im, (x, y))
                d.text((x, y + H + 6), f"{t:.1f}s", fill="#888", font=fonte)
        nav.close()
    (proj / "build" / "_q.png").unlink(missing_ok=True)
    out = proj / "build" / "quadros.png"
    folha.save(out)
    print(f"Folha de quadros: {out}")
    for a in dict.fromkeys(avisos):
        print("  ⚠", a)


def acha_trilha(proj, video):
    """trilha = video.json["trilha"]["arquivo"] ou um arquivo trilha.* na pasta do projeto"""
    cfg = dict(video.get("trilha") or {})
    if cfg.get("ativa") is False:
        return None
    arq = cfg.get("arquivo")
    if not arq:
        achado = next((p for p in sorted(proj.iterdir()) if p.stem == "trilha" and p.suffix.lower()
                       in (".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac")), None)
        if not achado:
            return None
        arq = achado.name
    cfg["arquivo"] = str(proj / arq)
    cfg.setdefault("inicio", 0.0)
    cfg.setdefault("volume", 0.18 if video.get("audio") else 0.55)
    return cfg


def mixa_audio(proj, video, eventos, saida):
    """voz + trilha (abaixa sozinha quando há fala) + efeitos sonoros → saida (m4a). Devolve False se não há áudio."""
    dur = video["duracao"]
    sons_dir = RAIZ / "estilo" / "sons"
    cfg_sons = video.get("sons", {})
    vol_sfx = float(cfg_sons.get("volume", 0.45)) if isinstance(cfg_sons, dict) else 0.45
    trilha = acha_trilha(proj, video)
    entradas, filtros, barramentos = [], [], []
    k = 0
    voz = None
    if video.get("audio"):
        entradas += ["-i", str(proj / video["audio"])]
        voz = k; k += 1
    if trilha:
        entradas += ["-ss", f"{trilha['inicio']:.3f}", "-i", trilha["arquivo"]]
        tri = k; k += 1
    sfx = []
    for e in eventos:
        arq = sons_dir / f"{e['som']}.wav"
        if not arq.exists():
            arq = proj / "sons" / f"{e['som']}.wav"   # sons próprios do projeto
        if not arq.exists():
            print(f"  ⚠ som '{e['som']}' não existe (estilo/sons/ ou projeto/sons/)"); continue
        entradas += ["-i", str(arq)]
        sfx.append((k, e)); k += 1
    if voz is None and not trilha and not sfx:
        return False
    if voz is not None:
        filtros.append(f"[{voz}:a]aformat=sample_rates=44100:channel_layouts=stereo,apad,atrim=0:{dur:.3f},asplit=2[voz][sc]")
        barramentos.append("[voz]")
    if trilha:
        fade_ini = max(0.0, dur - 1.5)
        filtros.append(f"[{tri}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{dur:.3f},"
                       f"volume={trilha['volume']},afade=t=in:d=0.6,afade=t=out:st={fade_ini:.2f}:d=1.5[mus0]")
        if voz is not None:   # ducking: a música baixa enquanto alguém fala
            forca = {"leve": 2.5, "medio": 4, "forte": 8}.get(str(trilha.get("abaixar", "medio")), 4)
            filtros.append(f"[mus0][sc]sidechaincompress=threshold=0.05:ratio={forca}:attack=15:release=350:makeup=1[mus]")
        else:
            filtros.append("[mus0]anull[mus]")
        barramentos.append("[mus]")
    elif voz is not None:
        filtros.append("[sc]anullsink")
    for j, (idx, e) in enumerate(sfx):
        ms = int(e["t"] * 1000)
        filtros.append(f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                       f"volume={vol_sfx * e.get('vol', 1):.3f},adelay={ms}|{ms}[s{j}]")
        barramentos.append(f"[s{j}]")
    filtros.append(f"{''.join(barramentos)}amix=inputs={len(barramentos)}:normalize=0:dropout_transition=0,"
                   f"atrim=0:{dur:.3f},alimiter=limit=0.95[out]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", ";".join(filtros),
           "-map", "[out]", "-c:a", "aac", "-b:a", "192k", str(saida)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("Falha ao mixar o áudio:\n" + r.stderr[-1500:])
    partes = (["voz"] if voz is not None else []) + (["trilha"] if trilha else []) + ([f"{len(sfx)} efeitos"] if sfx else [])
    print("  áudio: " + " + ".join(partes))
    return True


def gera_capa(proj, video):
    """capa.html (um <section class="cena capa">) → build/capa.png 1080×1920, sem animação"""
    arq = proj / "capa.html"
    if not arq.exists():
        return None
    from playwright.sync_api import sync_playwright
    css = (RAIZ / "estilo" / "marca.css").read_text(encoding="utf-8")
    css = css.replace("../../../estilo/fontes/", (RAIZ / "estilo" / "fontes").as_uri() + "/")
    if (proj / "estilo.css").exists():
        css += (proj / "estilo.css").read_text(encoding="utf-8")
    html = arq.read_text(encoding="utf-8")
    html = re.sub(r'((?:src|href)=["\']|url\(["\']?)(assets|personagens)/', r"\1../\2/", html)
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}'
           f' section.cena{{visibility:visible}}</style></head><body><div id="palco">{html}</div></body></html>')
    tmp = proj / "build" / "_capa.html"
    tmp.write_text(doc, encoding="utf-8")
    out = proj / "build" / "capa.png"
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pag = nav.new_page(viewport={"width": 1080, "height": 1920})
        pag.goto(tmp.as_uri()); pag.evaluate("document.fonts.ready")
        pag.locator("#palco").screenshot(path=str(out))
        nav.close()
    tmp.unlink(missing_ok=True)
    print(f"  capa: {out}")
    return out


def poe_capa(capa, video_mp4, fps, dur_capa=0.5):
    """cola a capa como os primeiros 0,5s do vídeo (o Buffer usa esse quadro como capa do Reels)"""
    tmp = video_mp4.with_name("_com_capa.mp4")
    ms = int(dur_capa * 1000)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(fps), "-t", f"{dur_capa}", "-i", str(capa),
           "-i", str(video_mp4), "-filter_complex",
           f"[0:v]scale=1080:1920,format=yuv420p,setsar=1[c];[1:v]setsar=1[v];[c][v]concat=n=2:v=1:a=0[vo];"
           f"[1:a]adelay={ms}|{ms}[ao]",
           "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)]
    if subprocess.run(cmd).returncode == 0:
        tmp.replace(video_mp4)
        print(f"  capa colada no início ({dur_capa}s). No Buffer use thumbnailOffset = 200 ms.")


def renderiza(proj, video, index, fps, so_cena=None):
    from playwright.sync_api import sync_playwright
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg não encontrado. Mac: brew install ffmpeg")
    ini, fim = 0.0, video["duracao"]
    if so_cena:
        c = next((c for c in video["cenas"] if c["id"] == so_cena), None)
        if not c: sys.exit(f"cena {so_cena} não existe")
        ini, fim = c["inicio"], c["fim"]
    n = int(round((fim - ini) * fps))
    nome = f"cena-{so_cena}.mp4" if so_cena else "video.mp4"
    build = proj / "build"
    so_video, so_audio, out = build / "_video.mp4", build / "_audio.m4a", build / nome
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-r", str(fps), str(so_video)], stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        nav, pag, avisos = abre(pw, index)
        modo_sons = video.get("sons", {}).get("modo", "auto") if isinstance(video.get("sons"), dict) else video.get("sons", "auto")
        eventos = pag.evaluate(f"window.__eventosSom({json.dumps(modo_sons)})")
        for f in range(n):
            pag.evaluate(f"window.__seek({ini + f / fps})")
            ff.stdin.write(pag.screenshot(type="jpeg", quality=92))
            if f % fps == 0:
                print(f"\r  renderizando {f/fps:5.1f}s / {(fim-ini):.1f}s", end="", flush=True)
        nav.close()
    ff.stdin.close(); ff.wait()
    print()
    tem_audio = mixa_audio(proj, video, eventos, so_audio)
    if tem_audio:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(so_video), "-ss", f"{ini:.3f}", "-t", f"{fim-ini:.3f}",
                        "-i", str(so_audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", str(out)], check=True)
    else:
        so_video.replace(out)
    for tmp in (so_video, so_audio):
        tmp.unlink(missing_ok=True)
    if not so_cena:
        capa = gera_capa(proj, video)
        if capa and tem_audio and video.get("capa_no_video", True):
            poe_capa(capa, out, fps)
        elif not capa:
            print("  ⚠ sem capa.html: todo Reels precisa de capa chamativa (veja CLAUDE.md)")
    print(f"Pronto: {out}")
    for a in dict.fromkeys(avisos):
        print("  ⚠", a)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--quadros", action="store_true")
    ap.add_argument("--cena")
    ap.add_argument("--fps", type=int)
    ap.add_argument("--rapido", action="store_true")
    a = ap.parse_args()
    proj = Path(a.projeto).resolve()
    vj = proj / "video.json"
    if not vj.exists():
        sys.exit("Sem video.json. Rode antes: python3 engine/tempos.py " + a.projeto)
    video = json.loads(vj.read_text(encoding="utf-8"))
    index = compoe(proj, video)
    if a.preview:
        print(f"Preview: abra {index} no Chrome")
        return
    if a.quadros:
        gera_capa(proj, video)
        return quadros(proj, video, index)
    fps = a.fps or (15 if a.rapido else video.get("fps", 30))
    renderiza(proj, video, index, fps, a.cena)


if __name__ == "__main__":
    main()
