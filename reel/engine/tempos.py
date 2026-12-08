#!/usr/bin/env python3
"""Lê roteiro.md (+ narração, se houver) e gera os tempos do vídeo.

  python3 engine/tempos.py projetos/<nome>

Saídas no projeto:
  legendas.json  -> todas as palavras com início/fim (segundos), para a legenda karaokê
  video.json     -> cenas com início/fim + palavras da fala de cada cena em tempo LOCAL
                    (é isso que os animadores usam para sincronizar efeitos com a voz)

Com narracao.(mp3|m4a|wav|...) na pasta: transcreve com faster-whisper e alinha ao roteiro.
Sem narração: estima o ritmo de fala (~2,6 palavras/s) — bom para rascunho e preview.
"""
import difflib, json, re, subprocess, sys, unicodedata
from pathlib import Path

EXT_AUDIO = (".mp3", ".m4a", ".wav", ".aac", ".ogg", ".flac", ".mp4", ".mov")


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def le_roteiro(caminho):
    txt = caminho.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    if m:
        for linha in m.group(1).splitlines():
            if ":" in linha:
                k, v = linha.split(":", 1)
                meta[k.strip()] = v.strip()
        txt = txt[m.end():]
    cenas, atual, campo = [], None, None
    for linha in txt.splitlines():
        h = re.match(r"^##\s+(C\d+)\s*[·\-—:|]?\s*(.*)$", linha.strip(), re.I)
        if h:
            atual = {"id": h.group(1).lower(), "nome": h.group(2).strip(), "fala": "", "visual": "",
                     "imagem": "", "voz": "", "pausa": 0.0}
            cenas.append(atual); campo = None
            continue
        if atual is None:
            continue
        c = re.match(r"^\s*(FALA|VISUAL|PAUSA|NOTAS?|IMAGEM|VOZ)\s*:\s*(.*)$", linha, re.I)
        if c:
            campo = c.group(1).upper()
            val = c.group(2).strip()
            if campo == "PAUSA":
                atual["pausa"] = float(re.sub(r"[^\d.]", "", val) or 0); campo = None
            elif campo == "FALA":
                atual["fala"] = val
            elif campo == "VOZ":
                atual["voz"] = val.lower(); campo = None
            elif campo in ("VISUAL", "IMAGEM"):
                atual[campo.lower()] = val
            continue
        if campo in ("FALA", "VISUAL", "IMAGEM") and linha.strip() and not linha.startswith("#"):
            chave = campo.lower()
            atual[chave] = (atual[chave] + " " + linha.strip()).strip()
    if not cenas:
        sys.exit("roteiro.md sem cenas. Use cabeçalhos '## C01 · Nome' com linhas FALA: e VISUAL:")
    return meta, cenas


def estima(cenas):
    """Ritmo de fala estimado. Retorna lista de palavras {w,s,e,cena}."""
    t, palavras = 0.35, []
    for i, c in enumerate(cenas):
        for w in c["fala"].split():
            letras = len(norm(w))
            d = 0.10 + 0.046 * letras
            palavras.append({"w": w, "s": round(t, 3), "e": round(t + d, 3), "cena": i})
            t += d
            if re.search(r"[.!?…]$", w): t += 0.38
            elif re.search(r"[,;:]$", w): t += 0.18
            else: t += 0.03
        t += 0.22 + c.get("pausa", 0)
    return palavras, t + 0.9


def duracao_audio(audio):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
                             capture_output=True, text=True, check=True).stdout
        return float(out.strip())
    except Exception:
        return None


def transcreve(audio, cenas, modelo):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper não instalado. Rode ./setup.sh (ou pip install faster-whisper).")
    print(f"Transcrevendo {audio.name} com whisper '{modelo}' (a 1ª vez baixa o modelo)…")
    wm = WhisperModel(modelo, device="auto", compute_type="int8")
    roteiro_txt = " ".join(c["fala"] for c in cenas)
    segs, _ = wm.transcribe(str(audio), language="pt", word_timestamps=True,
                            initial_prompt=roteiro_txt[:800], vad_filter=True)
    ouvidas = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    ouvidas = [w for w in ouvidas if norm(w["w"])]
    # alinha palavras do roteiro com as ouvidas
    rot = [(w, i) for i, c in enumerate(cenas) for w in c["fala"].split()]
    a = [norm(w) for w, _ in rot]
    b = [norm(w["w"]) for w in ouvidas]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    mapa = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            mapa[blk.a + k] = blk.b + k
    # cena de cada palavra ouvida: pela âncora casada mais próxima anterior
    cena_de_b = [None] * len(b)
    for ia, ib in mapa.items():
        cena_de_b[ib] = rot[ia][1]
    ultima = 0
    for k in range(len(b)):
        if cena_de_b[k] is None: cena_de_b[k] = ultima
        ultima = cena_de_b[k]
    texto_de_b = {ib: rot[ia][0] for ia, ib in mapa.items()}  # grafia do roteiro (acentos, pontuação)
    palavras = []
    for k, w in enumerate(ouvidas):
        palavras.append({"w": texto_de_b.get(k, w["w"]), "s": w["s"], "e": w["e"], "cena": cena_de_b[k]})
    casadas = len(mapa) / max(1, len(a))
    print(f"Alinhamento roteiro × fala: {casadas:.0%} das palavras do roteiro reconhecidas.")
    if casadas < 0.7:
        print("ATENÇÃO: a narração diverge bastante do roteiro. Confira as cenas no preview.")
    fim = duracao_audio(audio) or (ouvidas[-1]["e"] + 0.8 if ouvidas else 5)
    return palavras, fim


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proj = Path(sys.argv[1]).resolve()
    modelo = sys.argv[2] if len(sys.argv) > 2 else "small"
    meta, cenas = le_roteiro(proj / "roteiro.md")
    audio = next((p for p in sorted(proj.iterdir()) if p.stem == "narracao" and p.suffix.lower() in EXT_AUDIO), None)
    if audio:
        palavras, total = transcreve(audio, cenas, modelo)
    else:
        print("Sem narracao.* na pasta — usando tempos estimados (rascunho).")
        palavras, total = estima(cenas)

    # limites de cena: começa um pouco antes da 1ª palavra dela
    inicios = []
    for i, c in enumerate(cenas):
        ws = [p for p in palavras if p["cena"] == i]
        inicios.append(max(0.0, ws[0]["s"] - 0.12) if ws else None)
    inicios[0] = 0.0
    for i in range(len(inicios)):  # cenas sem fala: meio do caminho
        if inicios[i] is None:
            prox = next((x for x in inicios[i + 1:] if x is not None), total)
            inicios[i] = (inicios[i - 1] + prox) / 2
    antigo = {}
    vj = proj / "video.json"
    if vj.exists():
        antigo = json.loads(vj.read_text(encoding="utf-8"))
    antigas = {c["id"]: c for c in antigo.get("cenas", [])}
    saida = []
    for i, c in enumerate(cenas):
        ini = round(inicios[i], 3)
        fim = round(inicios[i + 1] if i + 1 < len(cenas) else total, 3)
        loc = [{"w": p["w"], "s": round(p["s"] - ini, 2)} for p in palavras if p["cena"] == i]
        base = antigas.get(c["id"], {})
        saida.append({
            "id": c["id"], "nome": c["nome"], "inicio": ini, "fim": fim, "duracao": round(fim - ini, 2),
            "arquivo": base.get("arquivo", f"cenas/{c['id']}.html"),
            "fala": c["fala"], "visual": c["visual"], "imagem": c["imagem"], "voz": c["voz"], "palavras": loc,
        })
    video = {
        "titulo": meta.get("titulo", antigo.get("titulo", proj.name)),
        "largura": 1080, "altura": 1920, "fps": int(meta.get("fps", antigo.get("fps", 30))),
        "duracao": round(total, 2),
        "audio": audio.name if audio else None,
        "tempos": "narracao" if audio else "estimados",
        "legenda": antigo.get("legenda", {"ativa": True, "max_palavras": 3}),
        "sons": antigo.get("sons", {"modo": "auto", "volume": 0.45}),
        **({"gancho": meta.get("gancho") or antigo.get("gancho")} if (meta.get("gancho") or antigo.get("gancho")) else {}),
        **({"trilha": antigo["trilha"]} if "trilha" in antigo else {}),
        "cenas": saida,
    }
    vj.write_text(json.dumps(video, ensure_ascii=False, indent=2), encoding="utf-8")
    (proj / "legendas.json").write_text(
        json.dumps([{k: p[k] for k in ("w", "s", "e")} for p in palavras], ensure_ascii=False), encoding="utf-8")
    print(f"OK: {len(saida)} cenas, {total:.1f}s → video.json e legendas.json")
    for c in saida:
        flag = "  ⚠ longa" if c["duracao"] > 6 else ("  ⚠ curta" if c["duracao"] < 1.2 else "")
        print(f"  {c['id']}  {c['inicio']:6.2f}–{c['fim']:6.2f}s  ({c['duracao']:.1f}s)  {c['nome']}{flag}")


if __name__ == "__main__":
    main()
