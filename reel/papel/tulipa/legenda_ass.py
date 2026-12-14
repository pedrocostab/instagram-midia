import json, re
L=json.load(open('/home/claude/instagram-midia/reel/projetos/mercado-2026-12-14/legendas.json'))
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Gancho,Poppins,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,3,20,0,8,60,60,210,1
Style: Leg,Poppins,104,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,1,0,0,0,100,100,0,0,1,7,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev=[]
ev.append(f"Dialogue: 0,{ts(0)},{ts(30.3)},Gancho,,0,0,0,,UMA FLOR PELO\\NPREÇO DE UMA CASA")
# grupos de até 3 palavras, quebrando em pontuação
grp=[]; cur=[]
for w in L:
    cur.append(w)
    if len(cur)>=3 or re.search(r"[.,!?:;]$", w['w']):
        grp.append(cur); cur=[]
if cur: grp.append(cur)
for gi,g in enumerate(grp):
    end_g = grp[gi+1][0]['s'] if gi+1<len(grp) else g[-1]['e']+0.6
    for k,w in enumerate(g):
        s=w['s']; e= g[k+1]['s'] if k+1<len(g) else min(end_g, w['e']+0.5)
        if e<=s: continue
        parts=[]
        for j,x in enumerate(g):
            t=x['w'].upper()
            parts.append(("{\\c&H8FE32D&}"+t+"{\\c&HFFFFFF&}") if j==k else t)
        ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Leg,,0,0,0,,{{\\pos(540,1290)}}"+" ".join(parts))
open('/tmp/tulipa.ass','w').write(hdr+"\n".join(ev)+"\n")
print(len(grp),'grupos')
