#!/usr/bin/env python3
"""Trilhas originais por marca (sintetizadas, sem direitos de terceiros). Rode uma vez: python3 reel/gerar_trilhas.py"""
import numpy as np, wave, subprocess
from pathlib import Path
SR = 44100
nota = lambda f: 440 * 2 ** ((f - 69) / 12)

def faixa(bpm, dur, acordes, estilo, seed=1):
    rng = np.random.default_rng(seed); n = int(SR * dur); y = np.zeros(n); b = 60 / bpm
    for i in range(int(dur / (b * 4)) + 1):
        s = int(i * b * 4 * SR); m = min(n - s, int(b * 4 * SR))
        if m <= 0: break
        tt = np.arange(m) / SR
        for f in acordes[i % len(acordes)]:
            fr = nota(f); y[s:s+m] += 0.06 * (np.sin(2*np.pi*fr*tt) + 0.3*np.sin(2*np.pi*fr*2.003*tt)) * np.minimum(1, tt*3) * np.minimum(1, (m/SR - tt)*4)
    for k in range(int(dur / b)):
        s = int(k * b * SR); m = min(n - s, int(.3 * SR)); tt = np.arange(m) / SR
        if estilo != "cine" or k % 2 == 0:
            y[s:s+m] += np.sin(2*np.pi*(50 + 110*np.exp(-tt*28))*tt) * np.exp(-tt*10) * (1.2 if estilo == "cine" else 0.9)
        if estilo != "cine":
            h = int((k + .5) * b * SR); mm = min(n - h, int(.05 * SR))
            if mm > 0: y[h:h+mm] += rng.normal(0, 1, mm) * np.exp(-np.arange(mm)/SR*90) * 0.12
        if estilo == "pop" and k % 4 == 2:
            mm = min(n - s, int(.12 * SR)); y[s:s+mm] += rng.normal(0, 1, mm) * np.exp(-np.arange(mm)/SR*30) * 0.25
        if estilo == "eletro":
            ac = acordes[(k // 4) % len(acordes)]
            for j in range(2):
                ss = int((k + j/2) * b * SR); mm = min(n - ss, int(b/2 * SR))
                if mm > 0:
                    t2 = np.arange(mm) / SR; y[ss:ss+mm] += 0.07 * np.sign(np.sin(2*np.pi*nota(ac[(k*2+j) % 3] + 12)*t2)) * np.exp(-t2*9)
    f = int(.8 * SR); y[:f] *= np.linspace(0, 1, f); y[-int(1.5*SR):] *= np.linspace(1, 0, int(1.5*SR))
    return y / np.abs(y).max() * 0.85

def salva(nome, y):
    d = Path(__file__).parent / "trilhas"; d.mkdir(exist_ok=True)
    wav = d / f"{nome}.wav"; pcm = (np.stack([y, y], 1) * 32767).astype(np.int16)
    w = wave.open(str(wav), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-b:a", "160k", str(d / f"{nome}.mp3")], check=True); wav.unlink()

salva("unbroken", faixa(84, 80, [(57,60,64),(53,57,60),(48,52,55),(55,59,62)], "cine", 1))
salva("mercado", faixa(108, 80, [(60,64,67),(55,59,62),(57,60,64),(53,57,60)], "pop", 2))
salva("agents", faixa(122, 80, [(62,65,69),(58,62,65),(53,57,60),(60,64,67)], "eletro", 3))
print("ok")
