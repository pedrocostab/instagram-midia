#!/usr/bin/env python3
"""Transforma os posts de semanas/<semana>/conteudo.json em Reels (1080×1920) prontos para o Buffer.

  python3 reel/reel.py semanas/2026-12-07                  # todos os posts da semana
  python3 reel/reel.py semanas/2026-12-07 --so agents:2026-12-08 unbroken:2026-12-08
  python3 reel/reel.py semanas/2026-12-07 --desde 2026-12-09

Cada post vira um projeto em reel/projetos/<perfil>-<data>/ e sai em:
  reels/<data>/<pasta-do-perfil>-<slug>.mp4     (com a capa nos primeiros 0,5s)
  reels/<data>/<pasta-do-perfil>-<slug>-capa.png
e o manifest semanas/<semana>/reels.json (URL pública, legenda, horário) para criar/editar os posts no Buffer.

Regras de vídeo (gancho fixo, capa, sem legenda karaokê porque não há narração) seguem o CLAUDE.md do estúdio.
Para narração: grave narracao.m4a no projeto e rode de novo (o tempos.py alinha à voz).
"""
import argparse, asyncio, html, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "motor"))
from gerar import GRAFICOS, PERFIS, RAW  # noqa: E402

EMOJI = {"unbroken": "🔥", "mercado": "📈", "agents": "🤖"}
# formato com narração (posts com "cenas"): voz neural por perfil (edge-tts, precisa de speech.platform.bing.com liberado)
VOZ = {"unbroken": ("en-US-AndrewMultilingualNeural", "+4%"),
       "mercado": ("pt-BR-AntonioNeural", "+10%"),
       "agents": ("pt-BR-ThalitaMultilingualNeural", "+8%")}
CSS_VOZ = """
/* --- formato narrado (voz + legenda karaokê) --- */
:root{--leg-tamanho:82px;--leg-topo:66%}
#legenda{font-weight:800;text-transform:uppercase;letter-spacing:-.01em;text-shadow:0 4px 18px #000c}
#legenda span.ativa{background:var(--acento);color:var(--fundo-escuro,#000);text-shadow:none}
section.cena{padding-bottom:720px}
#palco.com-gancho section.cena{padding-top:520px}
.tela{font-size:112px;font-weight:800;line-height:1.0;letter-spacing:-.035em}
.tela.media{font-size:88px}
.emo{font-size:300px;line-height:1.1;margin-bottom:10px}
section.cena.azul{color:var(--fundo-escuro,#000)}
section.cena.azul .destaque{color:#000;text-decoration:underline;text-decoration-thickness:.1em;text-underline-offset:.1em}
#legenda.sobre-azul{color:#000;text-shadow:none}
#legenda.sobre-azul span.ativa{background:#000;color:var(--acento)}
.lista .item{font-size:74px;padding:24px 44px}
section.cena.azul .nmg{color:var(--fundo-escuro,#000)}
section.cena.azul .rotulo{color:#000a}
.nmg{font-size:230px;font-weight:800;line-height:.9;letter-spacing:-.05em;color:var(--acento)}
.rotulo{font-size:52px;font-weight:600;color:var(--tinta-suave)}
"""


def slug(t, n=40):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:n].strip("-")


def limpa(t):
    """texto falável: sem marcação **, __, ==, sem emojis/símbolos soltos"""
    t = re.sub(r"(\*\*|__|==)", "", t or "")
    return re.sub(r"\s+", " ", t.replace("\n", " ")).strip()


def marca(t):
    t = html.escape(t or "")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"==(.+?)==", r'<span class="marca-texto">\1</span>', t)
    t = re.sub(r"__(.+?)__", r'<span class="destaque">\1</span>', t)
    return t.replace("\n", "<br>")


def primeira(t):
    for w in limpa(t).split():
        if re.sub(r"[^\wÀ-ú]", "", w):
            return re.sub(r"[^\wÀ-ú]", "", w)
    return None


def ancora(t, cena_txt, extra=""):
    """@primeira-palavra se ela existir na fala da cena; senão um tempo fixo"""
    p = primeira(t)
    return f"@{p}{extra}" if p and p.lower() in cena_txt.lower() else "0.3"


def gancho_de(titulo, emoji, max_c=20):
    palavras = limpa(titulo).upper().replace("\n", " ").split()
    linhas, atual = [], ""
    for w in palavras:
        if len(atual) + len(w) + (1 if atual else 0) <= max_c:
            atual = (atual + " " + w).strip()
        else:
            linhas.append(atual); atual = w
    linhas.append(atual)
    if len(linhas) > 3:
        linhas = linhas[:3]; linhas[-1] += "…"
    if len(linhas[0]) + 2 <= max_c + 2:
        linhas[0] += " " + emoji
    return "|".join(linhas)


def fala_do_slide(s):
    partes = [s.get(k) for k in ("kicker", "num", "titulo", "sub", "texto") if s.get(k)]
    partes += s.get("itens", [])
    if s.get("tipo") == "citacao":
        partes = [s.get("texto", ""), s.get("autor", "")]
    if s.get("codigo"):   # tempo de leitura do código (≈ 1 palavra falada a cada 2 do bloco)
        palavras = re.sub(r"[^\wÀ-ú ]", " ", s["codigo"]).split()
        partes.append(" ".join(palavras[: max(4, len(palavras) // 2)]))
    if s.get("cta"):
        partes.append(s["cta"])
    t = ". ".join(limpa(p).rstrip(".") for p in partes if limpa(p))
    return t if t.endswith((".", "!", "?")) else t + "."


def cena_html(s, idx, total, cfg, perfil, fala):
    ent = ["corte", "desliza", "zoom", "desliza", "flash"][idx % 5] if idx else "corte"
    out = [f'<section class="cena" data-entrada="{ent}" data-camera="{"pull" if idx == total - 1 else "push"}">']
    if idx == 0 and s.get("tipo") != "citacao":
        out.append(f'<div class="icone" data-anim="pop" data-em="0.05" style="font-size:260px">{EMOJI[perfil]}</div>')
        if s.get("kicker"):
            out.append(f'<div class="titulo" data-anim="sobe" data-em="0.3" style="font-size:80px;color:var(--acento)">{marca(s["kicker"])}</div>')
        out.append("</section>")
        return "\n".join(out)
    if s.get("tipo") == "citacao":
        out.append(f'<div class="cit" data-anim="blur" data-em="0.2">{marca(s.get("texto"))}</div>')
        if s.get("autor"):
            out.append(f'<div class="texto acento" data-anim="fade" data-em="{ancora(s["autor"], fala)}">— {marca(s["autor"])}</div>')
    else:
        if s.get("kicker"):
            out.append(f'<div class="kk" data-anim="fade" data-em="0.05">{marca(s["kicker"])}</div>')
        if s.get("num"):
            out.append(f'<div class="nm" data-anim="pop" data-em="0.1">{marca(s["num"])}</div>')
        if s.get("titulo"):
            cls = "titulo" if len(limpa(s["titulo"])) < 40 else "titulo" + '" style="font-size:88px'
            anim = "carimbo" if idx == 0 else "sobe"
            out.append(f'<div class="{cls}" data-anim="{anim}" data-em="{ancora(s["titulo"], fala)}">{marca(s["titulo"])}</div>')
        for k in ("sub", "texto"):
            if s.get(k):
                out.append(f'<div class="texto" data-anim="sobe" data-em="{ancora(s[k], fala)}">{marca(s[k])}</div>')
        if s.get("itens"):
            out.append('<div class="lista">' if len(s["itens"]) <= 4 else '<div class="lista longa">')
            for it in s["itens"]:
                out.append(f'<div class="item" data-anim="esquerda" data-em="{ancora(it, fala)}">{marca(it)}</div>')
            out.append("</div>")
        if s.get("grafico"):
            out.append(f'<div data-anim="sobe" data-em="0.6">{GRAFICOS[s["grafico"]]()}</div>')
        if s.get("codigo"):
            out.append(f'<div class="cod" data-anim="fade" data-em="0.5">{html.escape(s["codigo"])}</div>')
    if idx == total - 1:  # tela final: perfil + chamada
        out.append(f'<img class="avatar" src="assets/perfil.png" data-anim="pop" data-em="0.4" style="width:180px;height:180px">')
        out.append(f'<div class="handle" data-anim="sobe" data-em="0.5" style="font-size:62px">{cfg["handle"]}</div>')
        if s.get("cta"):
            out.append(f'<div class="etiqueta" data-anim="pop" data-em="{ancora(s["cta"], fala)}" '
                       f'style="background:var(--acento);color:var(--fundo);font-size:44px">{marca(s["cta"])}</div>')
        if cfg.get("aviso"):
            out.append(f'<div class="pequeno" data-anim="fade" data-em="0.8">{cfg["aviso"]}</div>')
    out.append("</section>")
    return "\n".join(out)


async def _fala_edge(texto, voz, vel, dest):
    import edge_tts, os, ssl
    ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
    if Path(ca).exists():   # sessões com proxy próprio: confia no certificado dele
        import edge_tts.communicate as _c
        _c.SSL_CTX = ssl.create_default_context(cafile=ca)
    com = edge_tts.Communicate(texto, voz, rate=vel, boundary="WordBoundary")
    marcas = []
    with open(dest, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s0 = ch["offset"] / 1e7
                marcas.append({"w": ch["text"], "s": round(s0, 3), "e": round(s0 + ch["duration"] / 1e7, 3)})
    dest.with_suffix(".json").write_text(json.dumps(marcas, ensure_ascii=False), encoding="utf-8")


def narra(proj, perfil, falas):
    """uma faixa por cena em narracao_cenas/C01.mp3 (+ .json com o tempo de cada palavra)"""
    pasta = proj / "narracao_cenas"; pasta.mkdir(exist_ok=True)
    voz, vel = VOZ[perfil]
    for i, f in enumerate(falas):
        for tent in range(3):
            try:
                asyncio.run(_fala_edge(f, voz, vel, pasta / f"C{i+1:02d}.mp3")); break
            except Exception as e:
                if tent == 2:
                    sys.exit(f"Narração falhou ({e}). Libere speech.platform.bing.com em Configurações → Capacidades.")


def cena_voz_html(c, idx, total, cfg, perfil, fala):
    """cena do formato narrado: pouco texto na tela (a fala vai na legenda karaokê), visual forte e corte rápido"""
    ent = "corte" if idx == 0 else ["zoom", "flash", "desliza", "corte"][idx % 4]
    inverte = idx % 3 == 2 and not c.get("grafico") and idx != total - 1   # cena "invertida" (fundo na cor da marca) quebra a monotonia
    out = [f'<section class="cena{" azul" if inverte else ""}" data-entrada="{ent}" data-camera="{"pull" if idx == total - 1 else ("tremida" if idx == 0 else "push")}">']
    if c.get("emoji"):
        out.append(f'<div class="emo" data-anim="pop" data-em="0.02">{c["emoji"]}</div>')
    if c.get("num"):
        out.append(f'<div class="nmg" data-anim="carimbo" data-em="0.04">{marca(c["num"])}</div>')
    if c.get("tipo") == "citacao":
        out.append(f'<div class="cit" data-anim="blur" data-em="0.05">{marca(c.get("tela"))}</div>')
        if c.get("autor"):
            out.append(f'<div class="texto acento" data-anim="fade" data-em="{ancora(c["autor"], fala)}">— {marca(c["autor"])}</div>')
    elif c.get("tela"):
        cls = "tela" + (" media" if len(limpa(c["tela"])) > 28 else "")
        anim = "carimbo" if idx == 0 else "sobe"
        # o visual entra no corte (retenção): nada de cena vazia esperando a palavra
        out.append(f'<div class="{cls}" data-anim="{anim}" data-em="{"0.02" if idx == 0 else "0.06"}">{marca(c["tela"])}</div>')
    if c.get("rotulo"):
        out.append(f'<div class="rotulo" data-anim="fade" data-em="{ancora(c["rotulo"], fala)}">{marca(c["rotulo"])}</div>')
    if c.get("itens"):
        out.append('<div class="lista">' if len(c["itens"]) <= 4 else '<div class="lista longa">')
        for k, it in enumerate(c["itens"]):
            em = ancora(it, fala)
            if em == "0.3":          # palavra não está na fala: entra em sequência
                em = f"{0.15 + 0.55 * k:.2f}"
            out.append(f'<div class="item" data-anim="esquerda" data-em="{em}">{marca(it)}</div>')
        out.append("</div>")
    if c.get("grafico"):
        out.append(f'<div data-anim="sobe" data-em="0.1">{GRAFICOS[c["grafico"]]()}</div>')
    if idx == total - 1:
        out.append(f'<img class="avatar" src="assets/perfil.png" data-anim="pop" data-em="0.2" style="width:170px;height:170px">')
        out.append(f'<div class="handle" data-anim="sobe" data-em="0.3" style="font-size:58px">{cfg["handle"]}</div>')
        if cfg.get("aviso"):
            out.append(f'<div class="pequeno" data-anim="fade" data-em="0.6">{cfg["aviso"]}</div>')
    out.append("</section>")
    return "\n".join(out)


def capa_html(s, cfg, perfil):
    cores = {"unbroken": ("#1E1E22", "#0B0B0C", "#E7B14C", "#0B0B0C"),
             "mercado": ("#1F5A44", "#04130F", "#2BE38D", "#04130F"),
             "agents": ("#2A1D6E", "#08061C", "#22E1FF", "#08061C")}[perfil]
    titulo = marca(s.get("titulo", "")).replace("<br>", " ")
    titulo = re.sub(r'<span class="(destaque|marca-texto)">(.+?)</span>',
                    r'<span style="background:#FFD84D;color:#111;padding:0 .12em;border-radius:.12em">\2</span>', titulo)
    kicker = marca(s.get("kicker", "")).upper()
    return f'''<section class="cena capa" style="padding:0 70px;justify-content:center;gap:0;background:radial-gradient(90% 55% at 50% 45%,{cores[0]} 0%,{cores[1]} 75%)">
  <div style="display:flex;flex-direction:column;align-items:center;gap:40px;margin-top:-40px">
    {f'<div style="font-size:40px;font-weight:700;letter-spacing:.14em;padding:16px 34px;border-radius:999px;background:{cores[2]};color:{cores[3]};text-align:center">{kicker}</div>' if kicker else ""}
    <div style="font-size:200px;line-height:1">{EMOJI[perfil]}</div>
    <div style="font-size:112px;font-weight:700;line-height:1.02;letter-spacing:-.035em;text-align:center;color:#fff;text-shadow:0 6px 30px #000a">{titulo}</div>
  </div>
  <div style="position:absolute;bottom:300px;left:0;right:0;text-align:center;font-size:40px;font-weight:600;color:#ffffffaa">{cfg["handle"]}</div>
</section>'''


def roda(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(cmd)}\n{r.stdout[-800:]}\n{r.stderr[-1500:]}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("semana"); ap.add_argument("--so", nargs="*"); ap.add_argument("--desde")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--voz-dir", help="pasta com narração já gravada: <perfil>-<data>/C01.aiff…")
    a = ap.parse_args()
    pasta_sem = (RAIZ / a.semana).resolve()
    dados = json.loads((pasta_sem / "conteudo.json").read_text(encoding="utf-8"))
    man_arq = pasta_sem / "reels.json"
    manifesto = json.loads(man_arq.read_text(encoding="utf-8")) if man_arq.exists() else {"semana": dados["semana"], "posts": []}
    feitos = {(p["perfil"], p["data"]): p for p in manifesto["posts"]}
    for post in dados["posts"]:
        chave = f'{post["perfil"]}:{post["data"]}'
        if a.so and chave not in a.so:
            continue
        if a.desde and post["data"] < a.desde:
            continue
        perfil, cfg = post["perfil"], PERFIS[post["perfil"]]
        proj = AQUI / "projetos" / f"{perfil}-{post['data']}"
        if proj.exists():
            shutil.rmtree(proj)
        (proj / "cenas").mkdir(parents=True); (proj / "assets").mkdir()
        shutil.copy(RAIZ / cfg["avatar"], proj / "assets" / "perfil.png")
        shutil.copy(AQUI / "marcas" / f"{perfil}.css", proj / "estilo.css")
        shutil.copy(AQUI / "trilhas" / f"{perfil}.mp3", proj / "trilha.mp3")
        if post.get("cenas"):       # formato narrado (padrão desde 12/12/2026)
            cenas = post["cenas"]
            (proj / "estilo.css").write_text((proj / "estilo.css").read_text(encoding="utf-8") + CSS_VOZ, encoding="utf-8")
            rot = ["---", f"titulo: {post.get('tema','')}", f"gancho: {post['gancho']}", "---", ""]
            falas = [limpa(c["fala"]) for c in cenas]
            for i, f in enumerate(falas):
                rot += [f"## C{i+1:02d} · cena {i+1}", f"FALA: {f}", "PAUSA: 0.05" if i < len(cenas) - 1 else "PAUSA: 1.4", ""]
            (proj / "roteiro.md").write_text("\n".join(rot), encoding="utf-8")
            for i, c in enumerate(cenas):
                (proj / "cenas" / f"c{i+1:02d}.html").write_text(cena_voz_html(c, i, len(cenas), cfg, perfil, falas[i]), encoding="utf-8")
            (proj / "capa.html").write_text(capa_html(post.get("capa") or {"titulo": post.get("tema", "")}, cfg, perfil), encoding="utf-8")
            vd = Path(a.voz_dir) / f"{perfil}-{post['data']}" if a.voz_dir else None
            if vd and vd.is_dir():   # narração já gravada (ex.: vozes do macOS): C01.aiff, C02.aiff…
                (proj / "narracao_cenas").mkdir(exist_ok=True)
                for f in sorted(vd.iterdir()):
                    shutil.copy(f, proj / "narracao_cenas" / f.name)
            else:
                narra(proj, perfil, falas)
            eng = AQUI / "engine"
            roda([sys.executable, str(eng / "tempos.py"), str(proj)])
            vj = proj / "video.json"; v = json.loads(vj.read_text(encoding="utf-8"))
            v["legenda"] = {"ativa": True, "max_palavras": 3}; v["sons"] = {"modo": "auto", "volume": 0.3}
            v["capa_no_video"] = False   # o 1º quadro já é o gancho em movimento; capa só como PNG/thumbnail
            vj.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
            capa_ms, extra = 1200, 0.0
        else:
            capa_ms, extra = 200, 0.5
        if not post.get("cenas"):
          slides = post["slides"]
          capa = slides[0]
          rot = ["---", f"titulo: {post.get('tema','')}", f"gancho: {gancho_de(capa.get('titulo') or post.get('tema',''), EMOJI[perfil])}", "---", ""]
          falas = []
          for i, s in enumerate(slides):
              f = fala_do_slide(s) if (i or s.get("tipo") == "citacao" or not s.get("titulo")) else (limpa(s.get("titulo", "")) + ".")
              falas.append(f)
              rot += [f"## C{i+1:02d} · slide {i+1}", f"FALA: {f}", "PAUSA: 0.5" if i < len(slides) - 1 else "PAUSA: 2.0", ""]
          (proj / "roteiro.md").write_text("\n".join(rot), encoding="utf-8")
          for i, s in enumerate(slides):
              (proj / "cenas" / f"c{i+1:02d}.html").write_text(cena_html(s, i, len(slides), cfg, perfil, falas[i]), encoding="utf-8")
          (proj / "capa.html").write_text(capa_html(capa, cfg, perfil), encoding="utf-8")
          eng = AQUI / "engine"
          roda([sys.executable, str(eng / "tempos.py"), str(proj)])
          vj = proj / "video.json"; v = json.loads(vj.read_text(encoding="utf-8"))
          v["legenda"] = {"ativa": False}; v["sons"] = {"modo": "auto", "volume": 0.4}
          vj.write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            roda([sys.executable, str(eng / "trilha.py"), str(proj), "sincronizar"])
        except SystemExit:
            print("  (sem sincronizar batidas)")
        print(f"→ {chave}  {v['duracao']:.0f}s  renderizando…", flush=True)
        roda([sys.executable, str(eng / "render.py"), str(proj), "--fps", str(a.fps)])
        destino = RAIZ / "reels" / post["data"]; destino.mkdir(parents=True, exist_ok=True)
        nome = f'{cfg["pasta"]}-{slug(post.get("tema","reel"))}'
        n = 1
        while (destino / f"{nome}.mp4").exists():   # nunca sobrescrever (cache do raw.githubusercontent)
            n += 1; nome = f'{cfg["pasta"]}-{slug(post.get("tema","reel"))}-v{n}'
        shutil.copy(proj / "build" / "video.mp4", destino / f"{nome}.mp4")
        shutil.copy(proj / "build" / "capa.png", destino / f"{nome}-capa.png")
        if man_arq.exists():
            for p0 in json.loads(man_arq.read_text(encoding="utf-8"))["posts"]:
                feitos.setdefault((p0["perfil"], p0["data"]), p0)
        feitos[(perfil, post["data"])] = {
            "perfil": perfil, "handle": cfg["handle"], "canal": cfg["canal"], "data": post["data"], "hora": post["hora"],
            "tema": post.get("tema", ""), "legenda": post["legenda"],
            "video": RAW + f'reels/{post["data"]}/{nome}.mp4', "capa": RAW + f'reels/{post["data"]}/{nome}-capa.png',
            "duracao": v["duracao"] + extra, "thumbnailOffset": capa_ms}
        manifesto["posts"] = sorted(feitos.values(), key=lambda p: (p["data"], p["hora"]))
        man_arq.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"   ok: reels/{post['data']}/{nome}.mp4", flush=True)


if __name__ == "__main__":
    main()
