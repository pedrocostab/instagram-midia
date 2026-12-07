#!/usr/bin/env python3
"""Gera os carrosséis da semana a partir de semanas/<AAAA-MM-DD>/conteudo.json.

  python3 motor/gerar.py semanas/2026-12-07

Saídas:
  <perfil>/<data>/01.png …            slides 1080×1350 (4:5), servidos por raw.githubusercontent.com
  semanas/<semana>/manifest.json      posts com horário, legenda e URLs públicas — é o que vai pro Buffer
  semanas/<semana>/previa.png         folha com a capa de todos os posts (para aprovar rápido)

Requisitos: pip install playwright pillow && python3 -m playwright install chromium
"""
import html, json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MOTOR = RAIZ / "motor"
RAW = "https://raw.githubusercontent.com/pedrocostab/instagram-midia/main/"

PERFIS = {
    "unbroken": {"classe": "unbroken", "handle": "@unbrokenmindset.co", "pasta": "unbrokenmindset",
                 "avatar": "perfis/perfil-unbrokenmindset.png", "canal": "6b0d34178541f09ecbf312a0", "arraste": "Swipe →"},
    "mercado": {"classe": "mercado", "handle": "@mercadodeformafacil", "pasta": "mercadodeformafacil",
                "avatar": "perfis/perfil-mercadodeformafacil.png", "canal": "6b15ec605ead0a865d3a7a4e", "arraste": "Arraste →",
                "aviso": "Conteúdo educativo. Não é recomendação de investimento."},
    "agents": {"classe": "agents", "handle": "@agentscreation", "pasta": "agentscreation",
               "avatar": "perfis/perfil-agentscreation.png", "canal": "6b15ecd95ead0a865d3a8790", "arraste": "Arraste →"},
}


def e(t):
    """escapa HTML mas permite **negrito** e ==marca-texto=="""
    t = html.escape(t or "")
    import re
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"==(.+?)==", r'<span class="marca-texto">\1</span>', t)
    t = re.sub(r"__(.+?)__", r'<span class="destaque">\1</span>', t)
    return t.replace("\n", "<br>")


# ---------------- gráficos (perfil de mercado) ----------------
def svg_candles(serie, linhas=None, w=880, h=470):
    lo = min(min(c) for c in serie); hi = max(max(c) for c in serie)
    pad = (hi - lo) * 0.08; lo -= pad; hi += pad
    y = lambda v: h - (v - lo) / (hi - lo) * h
    n = len(serie); passo = w / n; larg = passo * 0.56
    out = [f'<svg class="grafico" viewBox="0 0 {w} {h}">']
    for nome, valor, cor in (linhas or []):
        out.append(f'<line x1="0" y1="{y(valor):.0f}" x2="{w}" y2="{y(valor):.0f}" stroke="{cor}" stroke-width="5" stroke-dasharray="18 12"/>'
                   f'<text x="{w-8}" y="{y(valor)-14:.0f}" fill="{cor}" font-size="30" font-weight="700" text-anchor="end" font-family="P">{nome}</text>')
    for i, (o, a, b, f) in enumerate(serie):
        x = i * passo + passo / 2; cor = "#2BE38D" if f >= o else "#FF5A5A"
        out.append(f'<line x1="{x:.0f}" y1="{y(a):.0f}" x2="{x:.0f}" y2="{y(b):.0f}" stroke="{cor}" stroke-width="5" stroke-linecap="round"/>')
        topo, base = y(max(o, f)), y(min(o, f))
        out.append(f'<rect x="{x-larg/2:.0f}" y="{topo:.0f}" width="{larg:.0f}" height="{max(6, base-topo):.0f}" rx="6" fill="{cor}"/>')
    out.append("</svg>")
    return "".join(out)


def serie(movimentos, inicio=100.0):
    """gera candles determinísticos a partir de uma lista de variações de fechamento"""
    s, p = [], inicio
    for k, d in enumerate(movimentos):
        o = p; f = p + d
        a = max(o, f) + abs(d) * 0.35 + 0.6; b = min(o, f) - abs(d) * 0.35 - 0.6
        s.append((o, a, b, f)); p = f
    return s


def svg_candle_anatomia(w=880, h=470):
    return f'''<svg class="grafico" viewBox="0 0 {w} {h}" font-family="P">
<g transform="translate(170,0)">
 <line x1="110" y1="20" x2="110" y2="450" stroke="#2BE38D" stroke-width="8" stroke-linecap="round"/>
 <rect x="50" y="110" width="120" height="240" rx="12" fill="#2BE38D"/>
 <line x1="440" y1="20" x2="440" y2="450" stroke="#FF5A5A" stroke-width="8" stroke-linecap="round"/>
 <rect x="380" y="110" width="120" height="240" rx="12" fill="#FF5A5A"/>
</g>
<g fill="#FFFFFF" font-size="28" font-weight="500">
 <text x="0" y="40">máxima</text><text x="0" y="128">fechamento</text><text x="0" y="350">abertura</text><text x="0" y="450">mínima</text>
 <text x="690" y="40">máxima</text><text x="690" y="128">abertura</text><text x="690" y="350">fechamento</text><text x="690" y="450">mínima</text>
</g></svg>'''


def svg_juros(w=880, h=470, anos=30, taxa=0.10):
    pts_s, pts_c = [], []
    vmax = (1 + taxa) ** anos
    for k in range(anos + 1):
        x = k / anos * w
        pts_c.append(f"{x:.0f},{h - ((1+taxa)**k - 1) / (vmax - 1) * (h-20):.0f}")
        pts_s.append(f"{x:.0f},{h - (taxa*k) / (vmax - 1) * (h-20):.0f}")
    return (f'<svg class="grafico" viewBox="0 0 {w} {h}" font-family="P">'
            f'<polyline points="{" ".join(pts_s)}" fill="none" stroke="#A7C4B9" stroke-width="7" stroke-dasharray="16 12"/>'
            f'<polyline points="{" ".join(pts_c)}" fill="none" stroke="#2BE38D" stroke-width="10" stroke-linecap="round"/>'
            f'<text x="{w-10}" y="60" fill="#2BE38D" font-size="32" font-weight="700" text-anchor="end">juros compostos</text>'
            f'<text x="{w-10}" y="{h-40}" fill="#A7C4B9" font-size="30" font-weight="500" text-anchor="end">juros simples</text></svg>')


GRAFICOS = {
    "candle": lambda: svg_candle_anatomia(),
    "alta": lambda: svg_candles(serie([3, -1.5, 4, -2, 5, -1, 4.5, -2.5, 6, 3])),
    "baixa": lambda: svg_candles(serie([-3, 1.5, -4, 2, -5, 1, -4.5, 2.5, -6, -3])),
    "lateral": lambda: svg_candles(serie([3, -3, 2.5, -2.5, 3, -3.2, 2.8, -2.4, 3, -3]),
                                   [("resistência", 104.5, "#FF5A5A"), ("suporte", 98.6, "#2BE38D")]),
    "rompimento": lambda: svg_candles(serie([2, -2, 2.5, -2.4, 2, -1.5, 3, 5, 3, 4]), [("resistência", 104.0, "#FF5A5A")]),
    "juros": lambda: svg_juros(),
}


# ---------------- slides ----------------
def slide_html(p, s, n, total, cfg):
    t = s.get("tipo", "texto")
    corpo = ""
    if s.get("kicker"):
        corpo += f'<div class="kicker">{e(s["kicker"])}</div>'
    if s.get("num"):
        corpo += f'<div class="num">{e(s["num"])}</div>'
    if t == "citacao":
        corpo += f'<div class="citacao">{e(s.get("texto"))}</div>'
        if s.get("autor"):
            corpo += f'<div class="autor">— {e(s["autor"])}</div>'
    else:
        if s.get("titulo"):
            classe = "titulo medio" if len(s["titulo"]) > 48 else "titulo"
            tit = s["titulo"].replace("\n", " ") if n == 1 else s["titulo"]   # capa: quebra natural
            corpo += f'<div class="{classe}">{e(tit)}</div>'
        if s.get("sub"):
            corpo += f'<div class="sub">{e(s["sub"])}</div>'
        if s.get("texto"):
            corpo += f'<div class="corpo">{e(s["texto"])}</div>'
        if s.get("itens"):
            corpo += '<ul class="lista">' + "".join(f"<li>{e(i)}</li>" for i in s["itens"]) + "</ul>"
        if s.get("grafico"):
            corpo += GRAFICOS[s["grafico"]]()
        if s.get("codigo"):
            corpo += f'<div class="codigo">{html.escape(s["codigo"])}</div>'
        if s.get("cta"):
            corpo += f'<div class="cta">{e(s["cta"])}</div>'
    extra = ""
    if n == 1 and total > 1:
        extra += f'<div class="arraste">{cfg["arraste"]}</div>'
    else:
        extra += (f'<div class="rodape"><span class="marca"><img src="../{cfg["avatar"]}">{cfg["handle"]}</span>'
                  f'<span>{n}/{total}</span></div>')
    if cfg.get("aviso") and n == total:
        extra += f'<div class="aviso">{cfg["aviso"]}</div>'
    capa = " capa" if n == 1 else ""
    return f'<section class="slide {cfg["classe"]}{capa}" id="s{n}">{corpo}{extra}</section>'


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = (RAIZ / sys.argv[1]).resolve() if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1])
    dados = json.loads((pasta / "conteudo.json").read_text(encoding="utf-8"))
    from playwright.sync_api import sync_playwright
    manifesto, capas = [], []
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pag = nav.new_page(viewport={"width": 1080, "height": 1350})
        for post in dados["posts"]:
            cfg = PERFIS[post["perfil"]]
            destino = RAIZ / cfg["pasta"] / post["data"]
            destino.mkdir(parents=True, exist_ok=True)
            for velho in destino.glob("*.png"):
                velho.unlink()
            total = len(post["slides"])
            corpo = "".join(slide_html(post, s, k + 1, total, cfg) for k, s in enumerate(post["slides"]))
            doc = (f'<!doctype html><html><head><meta charset="utf-8"><base href="{MOTOR.as_uri()}/">'
                   f'<link rel="stylesheet" href="marcas.css"></head><body>{corpo}</body></html>')
            tmp = MOTOR / "_tmp.html"
            tmp.write_text(doc, encoding="utf-8")
            pag.goto(tmp.as_uri())
            pag.evaluate("document.fonts.ready")
            urls = []
            for k in range(total):
                arq = destino / f"{k+1:02d}.png"
                pag.locator(f"#s{k+1}").screenshot(path=str(arq))
                urls.append(RAW + f"{cfg['pasta']}/{post['data']}/{arq.name}")
            capas.append((post, destino / "01.png"))
            manifesto.append({"perfil": post["perfil"], "handle": cfg["handle"], "canal": cfg["canal"],
                              "data": post["data"], "hora": post["hora"], "tema": post.get("tema", ""),
                              "legenda": post["legenda"], "alt": post.get("alt", post.get("tema", "")),
                              "imagens": urls})
            print(f"  {cfg['handle']:22s} {post['data']} {post['hora']}  {total} slides  {post.get('tema','')}")
        nav.close()
    (MOTOR / "_tmp.html").unlink(missing_ok=True)
    (pasta / "manifest.json").write_text(json.dumps({"semana": dados["semana"], "posts": manifesto},
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
    # prévia: capas em grade (linhas = perfis, colunas = dias)
    from PIL import Image, ImageDraw, ImageFont
    perfis = [p for p in PERFIS if any(c[0]["perfil"] == p for c in capas)]
    datas = sorted({c[0]["data"] for c in capas})
    W, H = 216, 270
    folha = Image.new("RGB", (40 + len(datas) * (W + 16), 60 + len(perfis) * (H + 60)), "#111")
    d = ImageDraw.Draw(folha)
    try:
        f = ImageFont.truetype(str(MOTOR / "fontes/Poppins-Medium.ttf"), 20)
    except Exception:
        f = ImageFont.load_default()
    for post, img in capas:
        i, j = perfis.index(post["perfil"]), datas.index(post["data"])
        x, y = 20 + j * (W + 16), 50 + i * (H + 60)
        folha.paste(Image.open(img).resize((W, H)), (x, y))
        d.text((x, y + H + 6), f"{post['data'][5:]} {post['hora']}", fill="#aaa", font=f)
    folha.save(pasta / "previa.png")
    print(f"OK: {len(manifesto)} posts → {pasta/'manifest.json'}")


if __name__ == "__main__":
    main()
