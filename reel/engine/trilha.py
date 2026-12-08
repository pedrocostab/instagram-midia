#!/usr/bin/env python3
"""Trilha sonora: busca música livre no Openverse, baixa e alinha as batidas aos cortes de cena.

  python3 engine/trilha.py projetos/<slug> buscar "lofi calm"        # lista opções (licença CC0 / CC BY)
  python3 engine/trilha.py projetos/<slug> baixar 3                   # baixa a opção 3 da última busca
  python3 engine/trilha.py projetos/<slug> sincronizar                # acha o trecho da música cujas batidas
                                                                      # caem nos cortes de cena
  python3 engine/trilha.py projetos/<slug> volume 0.15                # volume da música (padrão 0.18 com voz)
  python3 engine/trilha.py projetos/<slug> remover

Também dá para usar uma música sua: salve como trilha.mp3 na pasta do projeto e rode "sincronizar".
Créditos de licença ficam em creditos.txt — cole na legenda do post quando a licença for CC BY.
Rode "sincronizar" de novo sempre que rodar tempos.py (os cortes mudam).
Termos de busca em inglês funcionam melhor: "upbeat corporate", "lofi", "epic cinematic", "funny ukulele",
"suspense", "news intro", "acoustic happy".
"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "estudio-video/1.0 (uso pessoal)"}


def le_video(proj):
    vj = proj / "video.json"
    if not vj.exists():
        sys.exit("Sem video.json. Rode antes: python3 engine/tempos.py " + str(proj))
    return vj, json.loads(vj.read_text(encoding="utf-8"))


def salva_video(vj, video):
    vj.write_text(json.dumps(video, ensure_ascii=False, indent=2), encoding="utf-8")


def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except Exception as e:
        sys.exit(f"Não consegui acessar o Openverse ({e}). Verifique a internet ou use uma música sua "
                 f"salva como trilha.mp3 na pasta do projeto.")


def buscar(proj, termo):
    dur_video = None
    if (proj / "video.json").exists():
        dur_video = json.loads((proj / "video.json").read_text(encoding="utf-8")).get("duracao")
    q = urllib.parse.urlencode({"q": termo, "license": "cc0,by", "category": "music",
                                "page_size": 20, "filter_dead": "true"})
    dados = json.loads(get(f"{API}?{q}"))
    res = []
    for r in dados.get("results", []):
        dur = (r.get("duration") or 0) / 1000
        if dur_video and dur and dur < dur_video + 2:   # precisa cobrir o vídeo todo
            continue
        res.append({"id": r["id"], "titulo": r.get("title"), "autor": r.get("creator"),
                    "licenca": f"CC {r.get('license', '').upper()} {r.get('license_version') or ''}".strip(),
                    "licenca_url": r.get("license_url"), "duracao": round(dur, 1), "url": r.get("url"),
                    "pagina": r.get("foreign_landing_url"), "fonte": r.get("source"),
                    "atribuicao": r.get("attribution")})
    res = res[:10]
    (proj / ".busca_trilha.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    if not res:
        print("Nada encontrado com duração suficiente. Tente outro termo (em inglês costuma render mais).")
    for i, r in enumerate(res, 1):
        print(f"{i:2d}. {r['titulo'][:48]:48s}  {r['duracao']:6.1f}s  {r['licenca']:10s}  {r['autor'] or ''}  [{r['fonte']}]")
        print(f"    ouvir: {r['pagina'] or r['url']}")


def baixar(proj, n):
    busca = proj / ".busca_trilha.json"
    if not busca.exists():
        sys.exit("Faça uma busca antes: trilha.py <projeto> buscar \"termo\"")
    r = json.loads(busca.read_text(encoding="utf-8"))[int(n) - 1]
    ext = Path(urllib.parse.urlparse(r["url"]).path).suffix or ".mp3"
    for velho in proj.glob("trilha.*"):
        velho.unlink()
    dest = proj / f"trilha{ext}"
    dest.write_bytes(get(r["url"]))
    cred = (f"Música: \"{r['titulo']}\" — {r['autor']} — {r['licenca']} ({r['licenca_url']})\n"
            f"Fonte: {r['pagina'] or r['url']}\n")
    if r.get("atribuicao"):
        cred += f"Atribuição sugerida: {r['atribuicao']}\n"
    (proj / "creditos.txt").write_text(cred, encoding="utf-8")
    vj, video = le_video(proj)
    antes = {k: v for k, v in video.get("trilha", {}).items() if k != "ativa"}
    video["trilha"] = {**antes, "arquivo": dest.name, "inicio": 0.0}
    salva_video(vj, video)
    print(f"Baixada: {dest.name}  ({r['licenca']})")
    if "BY" in r["licenca"]:
        print("Licença CC BY: credite o autor na legenda do post (texto pronto em creditos.txt).")
    sincronizar(proj)


def sincronizar(proj):
    vj, video = le_video(proj)
    tri = video.get("trilha", {})
    arq = tri.get("arquivo") or next((p.name for p in proj.glob("trilha.*")), None)
    if not arq:
        sys.exit("Sem trilha no projeto.")
    try:
        import librosa, numpy as np
    except ImportError:
        print("librosa não instalado (pip install librosa): trilha começa do início, sem alinhar batidas.")
        return
    y, sr = librosa.load(str(proj / arq), sr=22050, mono=True)
    dur_musica = len(y) / sr
    tempo, quadros = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    batidas = librosa.frames_to_time(quadros, sr=sr)
    bpm = float(np.atleast_1d(tempo)[0])
    cortes = np.array([c["inicio"] for c in video["cenas"][1:]])
    dur = video["duracao"]
    if len(batidas) < 4 or not len(cortes):
        print("Não deu para achar batidas claras; trilha começa do início.")
        return
    # testa cada ponto de partida possível e pontua quantos cortes caem em cima de uma batida
    limite = max(0.0, dur_musica - dur - 0.5)
    melhor, nota_melhor = 0.0, -1.0
    for inicio in np.arange(0, min(limite, 90) + 1e-9, 0.01):
        pos = cortes + inicio
        idx = np.clip(np.searchsorted(batidas, pos), 1, len(batidas) - 1)
        dist = np.minimum(np.abs(batidas[idx] - pos), np.abs(batidas[idx - 1] - pos))
        nota = float(np.exp(-(dist / 0.06) ** 2).sum()) - inicio * 0.002   # leve preferência por começar cedo
        if nota > nota_melhor:
            melhor, nota_melhor = float(inicio), nota
    # ajuste fino: puxa cada corte para a batida mais próxima se ela estiver até 0,25s antes
    # (ou 0,06s depois) — a cena só começa um pouco antes da fala, sem dessincronizar a voz
    bt_video = batidas - melhor
    meios = (bt_video[:-1] + bt_video[1:]) / 2          # contratempos também são pontos de corte musicais
    grade = np.sort(np.concatenate([bt_video, meios]))
    movidos = 0
    for i in range(1, len(video["cenas"])):
        c, ant = video["cenas"][i], video["cenas"][i - 1]
        corte = c["inicio"]
        janela = grade[(grade >= corte - 0.25) & (grade <= corte + 0.06)]
        if not len(janela):
            continue
        # prefere batida cheia; se não houver na janela, contratempo
        cheias = [g for g in janela if np.min(np.abs(bt_video - g)) < 0.01]
        b = (cheias or list(janela))[-1]
        delta = float(b - corte)
        if abs(delta) < 0.015:
            movidos += 1; continue
        if -0.25 <= delta <= 0.06 and b - ant["inicio"] > 0.6 and c["fim"] - b > 0.6:
            novo = round(float(b), 3)
            c["inicio"] = novo; ant["fim"] = novo
            for cc in (c, ant):
                cc["duracao"] = round(cc["fim"] - cc["inicio"], 2)
            c["palavras"] = [{**p, "s": round(p["s"] - delta, 2)} for p in c.get("palavras", [])]
            movidos += 1
    video["trilha"] = {**tri, "arquivo": arq, "inicio": round(melhor, 2), "bpm": round(bpm)}
    salva_video(vj, video)
    print(f"Trilha {arq}: {bpm:.0f} BPM · começa em {melhor:.2f}s da música · "
          f"{movidos} de {len(cortes)} cortes agora caem no ritmo (batida ou contratempo).")


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    proj, acao = Path(sys.argv[1]).resolve(), sys.argv[2]
    if acao == "buscar":
        buscar(proj, " ".join(sys.argv[3:]) or "background music")
    elif acao == "baixar":
        baixar(proj, sys.argv[3])
    elif acao == "sincronizar":
        sincronizar(proj)
    elif acao == "volume":
        vj, video = le_video(proj)
        video["trilha"] = {**video.get("trilha", {}), "volume": float(sys.argv[3])}
        salva_video(vj, video); print("ok")
    elif acao == "remover":
        vj, video = le_video(proj)
        video["trilha"] = {"ativa": False}
        salva_video(vj, video); print("trilha desligada (arquivos mantidos)")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
