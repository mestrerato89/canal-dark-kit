import sys
"""Gera um Short (9:16) a partir de roteiro-shorts-<tema>.md do episódio (EP02: krakatoa).

Uso:  python -I tools/build_short.py S1      (S1, S2 ou S3)
Depois: npx hyperframes check --json, snapshot e render.

Faz o seguinte:
1. lê a tabela do Short;
2. acha as frases-âncora nas palavras do Whisper do vídeo longo (words-cut.json);
3. corta o trecho da voz;
4. copia só os recursos usados;
5. monta uma composição por cena, mais o index.html.
O texto "fala" entra palavra por palavra no tempo da fala, e nas fotos e clipes a tarja cresce junto. Voz 0,15 s antes do visual.
"""
import json, os, re, sys, shutil, subprocess, html, random

SHORT = sys.argv[1] if len(sys.argv) > 1 else "S1"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.dirname(os.path.dirname(HERE))  # pasta do episódio (…\episodios\epNN-tema)
LONGO = os.path.join(EP, "producao", "longo")
TEMA = os.path.basename(EP).split("-", 1)[1]  # ep02-krakatoa -> krakatoa
ROTEIRO = os.path.join(EP, f"roteiro-shorts-{TEMA}.md")
THUMB = os.path.join(EP, "publicado", f"{TEMA}-thumb-FINAL.jpg")

W_, H_ = 1080, 1920
LEAD, SYNC, FIM_DUR = 0.25, 0.15, 1.5  # 19/11: cartão final 2,6 s -> 1,5 s (relatório 2026-11-19)
ORANGE, RED, CREAM, YELLOW = "#ff6a00", "#e0301e", "#f3ead8", "#f6d84a"
E = html.escape
tok = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
MOLDES = {"foto", "estudio", "objeto", "preto", "clipe", "numero", "carta", "fim"}
TRANS = {"corte", "flash", "chicote", "tremor", "zoom", "escurecer"}
SONS = {"whoosh", "impacto", "clique", "pedras", "—"}
FIX = {"6.44.": "6:44.", "st.": "Saint", "resident's": "Resident's"}
# Correção de sequência só na tela (EP03: o Whisper ouviu "a foot and arm"; a fala diz "a foot, an arm"): tokens -> palavras novas, mesmo número de palavras.
FIX_SEQ = {("foot", "and", "arm"): ["foot,", "an", "arm,"]}
COR = {
    "sweep": "radial-gradient(ellipse at 50% 38%,#f6f6f3 0%,#dcdcd8 55%,#9d9d99 100%)",
    "ocre": "radial-gradient(ellipse at 50% 42%,#caa56b 0%,#8a6430 55%,#3d2a12 100%)",
    "cinza": "radial-gradient(ellipse at 50% 42%,#a9a49b 0%,#6b675f 55%,#2c2a26 100%)",
    "noite": "radial-gradient(ellipse at 50% 40%,#2b3550 0%,#161c2e 60%,#07090f 100%)",
    "vinho": "radial-gradient(ellipse at 50% 40%,#7a1e24 0%,#4a0f14 60%,#1c0507 100%)",
    "brasa": "radial-gradient(ellipse at 50% 55%,#f6852c 0%,#b33c0e 55%,#3a0d02 100%)",
    "red": "radial-gradient(ellipse at 50% 40%,#e8463a 0%,#c42a20 60%,#7d140f 100%)",
    "preto": "#050505",
}
EXT_CREAM = "0 2px 0 #cdbfa6,0 4px 0 #b4a488,0 6px 0 #9b8a6d,0 8px 0 #7e6e54,0 16px 26px rgba(0,0,0,.55)"
EXT_RED = "0 2px 0 #b8261a,0 4px 0 #9c1f15,0 6px 0 #801910,0 8px 0 #63120b,0 16px 26px rgba(0,0,0,.45)"
CSS = f"""#root{{position:absolute;inset:0;overflow:hidden}}
.cam{{position:absolute;inset:0;transform-origin:50% 45%}}
.ln{{position:absolute;text-align:center;font-family:'Archivo Black';text-transform:uppercase;letter-spacing:-0.02em;line-height:0.95}}
.wd{{display:inline-block;margin:0 0.18em 0 0}}
.c3d{{color:{CREAM};text-shadow:{EXT_CREAM}}}
.r3d{{color:{RED};text-shadow:{EXT_RED}}}
.wh{{color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.6)}}
.ink{{color:#2a1a0c}}
.key{{color:{ORANGE}}}
.obj{{position:absolute;filter:drop-shadow(0 34px 34px rgba(0,0,0,.5))}}
.card{{position:absolute;border:14px solid #fff;box-shadow:0 30px 60px rgba(0,0,0,.5);overflow:hidden}}
.card img{{width:100%;height:100%;object-fit:cover}}
.ov{{position:absolute;inset:0;z-index:20;pointer-events:none}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 55%,rgba(0,0,0,.4) 100%);pointer-events:none;z-index:15}}"""


# ---------------- roteiro ----------------
def ler():
    cenas, dentro = [], False
    for line in open(ROTEIRO, encoding="utf-8"):
        if line.startswith("## "):
            dentro = line.startswith(f"## {SHORT} ")
            continue
        if not dentro or not line.startswith("|"):
            continue
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) < 7 or not cols[0].isdigit():
            continue
        p = {}
        if cols[3] not in ("", "—"):
            for part in cols[3].split(";"):
                if "=" in part:
                    k, v = part.split("=", 1)
                    p[k.strip()] = v.strip() if k.strip() != "suf" else v.rstrip()
        cenas.append({"n": int(cols[0]), "ancora": cols[1], "molde": cols[2], "p": p, "texto": cols[4], "trans": cols[5], "som": cols[6]})
    if not cenas:
        raise SystemExit(f"Short {SHORT} não encontrado em {ROTEIRO}")
    return cenas


cenas = ler()
W = json.load(open(os.path.join(LONGO, "tools", "words-cut.json"), encoding="utf-8"))
WT = [tok(x["w"]) for x in W]
erros, pos = [], None
for c in cenas:
    for k, val in (("molde", MOLDES), ("trans", TRANS), ("som", SONS)):
        if c[k] not in val:
            erros.append(f"cena {c['n']}: {k} desconhecido '{c[k]}'")
    if c["molde"] == "fim":
        continue
    p = [tok(x) for x in c["ancora"].split() if tok(x)]
    ini = 0 if pos is None else pos
    lim = len(WT) if pos is None else min(len(WT), pos + 400)
    achou = next((i for i in range(ini, lim) if WT[i:i + len(p)] == p), None)
    if achou is None:
        erros.append(f"cena {c['n']}: âncora não encontrada: \"{c['ancora']}\"")
        continue
    c["gi"] = achou
    pos = achou + len(p)
if erros:
    raise SystemExit("ROTEIRO COM ERRO:\n  " + "\n  ".join(erros))
fala = [c for c in cenas if c["molde"] != "fim"]
TRECHO = re.search(rf"## {SHORT} .*?\nTrecho: \"(.+?)\" → \"(.+?)\"", open(ROTEIRO, encoding="utf-8").read(), re.S)
fim_txt = [tok(x) for x in TRECHO.group(2).split() if tok(x)]
g_end = next(i for i in range(fala[-1]["gi"], len(WT)) if WT[i:i + len(fim_txt)] == fim_txt) + len(fim_txt) - 1
g0 = fala[0]["gi"]
CUT0 = max(0.0, W[g0]["s"] - 0.06)
CUT1 = W[g_end]["e"] + 0.45
w = []
for x in W[g0:g_end + 1]:
    y = dict(x)
    y["s"], y["e"] = x["s"] - CUT0, x["e"] - CUT0
    k = y["w"].lower()
    if k in FIX:
        y["w"] = FIX[k]
    w.append(y)
for seq, novo in FIX_SEQ.items():
    for k in range(len(w) - len(seq) + 1):
        if tuple(tok(w[k + q]["w"]) for q in range(len(seq))) == seq:
            for q, nw in enumerate(novo):
                w[k + q]["w"] = nw
for c in fala:
    c["i"] = c["gi"] - g0
for a, b in zip(fala, fala[1:]):
    a["fim_i"] = b["i"]
fala[-1]["fim_i"] = len(w)
T = lambda i: round(w[i]["s"] + LEAD, 3)
TE = lambda i: round(w[i]["e"] + LEAD, 3)
FALA_END = round(CUT1 - CUT0 + LEAD, 3)
TOTAL = round(FALA_END + FIM_DUR, 3)

# avisos de variedade
av = []
for k, c in enumerate(cenas):
    if k and cenas[k - 1]["molde"] == c["molde"]:
        av.append(f"cena {c['n']}: molde '{c['molde']}' repetido em seguida")
    if k and cenas[k - 1]["trans"] == c["trans"] and c["trans"] != "corte":
        av.append(f"cena {c['n']}: transição '{c['trans']}' repetida em seguida")
    im = c["p"].get("img") or c["p"].get("clip")
    if im and any(im in (x["p"].get("img"), x["p"].get("clip")) for x in cenas[max(0, k - 4):k]):
        av.append(f"cena {c['n']}: imagem {im} repetida em menos de 4 cenas")

# ---------------- recursos ----------------
for d in ("img", "clips", "el", "pers", "audio", "sfx"):
    os.makedirs(os.path.join(HERE, "assets", d), exist_ok=True)


def need(rel, src):
    dst = os.path.join(HERE, "assets", rel)
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
    return "assets/" + rel.replace("\\", "/")


for c in cenas:
    p = c["p"]
    if "img" in p:
        need(f"img/{p['img']}.jpg", os.path.join(LONGO, "assets", "img", p["img"] + ".jpg"))
    if "clip" in p:
        need(f"clips/{p['clip']}.mp4", os.path.join(LONGO, "assets", "clips", p["clip"] + ".mp4"))
    if "obj" in p:
        need(p["obj"], os.path.join(LONGO, "assets", p["obj"]))
need("el/fundo-papel-antigo.png", os.path.join(LONGO, "assets", "el", "fundo-papel-antigo.png"))
need("img/thumb.jpg", THUMB)
for f in os.listdir(os.path.join(LONGO, "assets", "sfx")):
    need("sfx/" + f, os.path.join(LONGO, "assets", "sfx", f))
need("audio/musica-longa.mp3", os.path.join(LONGO, "assets", "audio", "musica-longa.mp3"))
VOZ = f"voz-{SHORT}.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{CUT0:.3f}", "-to", f"{CUT1:.3f}",
                "-i", os.path.join(LONGO, "assets", "audio", "voz-cortada.wav"), "-af", "afade=t=out:st=%.3f:d=0.3" % (CUT1 - CUT0 - 0.3),
                os.path.join(HERE, "assets", "audio", VOZ)], check=True)
VOZ_DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                os.path.join(HERE, "assets", "audio", VOZ)], capture_output=True, text=True).stdout)


# ---------------- texto ----------------
def fit(text, width, base, height):
    ws = text.split() or ["X"]
    fs = base
    while fs > 40:
        cpl = width / (0.74 * fs)
        lines, cur = 1, 0
        for x in ws:
            L = len(x) + (1 if cur else 0)
            if cur + L > cpl and cur:
                lines, cur = lines + 1, len(x)
            else:
                cur += L
        if lines * fs <= height and max(len(x) for x in ws) <= cpl:
            return fs
        fs -= 4
    return fs


def chaves(c, idx):
    ks = [tok(x) for x in c["p"].get("chave", "").split(",") if tok(x)]
    return {i for i in idx if tok(w[i]["w"]) in ks}


def palavras(c, sid, idx, s, top, left, width, cls, base, height):
    idx = [i for i in idx if w[i]["w"]]
    txt = " ".join(w[i]["w"] for i in idx).upper()
    fs = fit(txt, width, base, height)
    ks = chaves(c, idx)
    spans, js = [], []
    for i in idx:
        spans.append(f'<span id="{sid}-{i}" class="wd {"key" if i in ks else ""}">{E(w[i]["w"].upper())}</span>')
        js.append(f'tl.fromTo("#{sid}-{i}",{{opacity:0,filter:"blur(14px)",scale:1.15}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.18,ease:"power3.out"}},{max(0, T(i) - s - 0.03):.3f});')
    return (f'<div id="{sid}" class="ln {cls}" style="top:{top}px;left:{left}px;width:{width}px;font-size:{fs}px;z-index:6" '
            f'data-layout-allow-overflow data-layout-allow-overlap>{" ".join(spans)}</div>'), js


def tarja(c, cid, idx, s, top, bg, fg, extra=""):
    """Tarja que cresce palavra por palavra, cada palavra no instante em que é falada."""
    idx = [i for i in idx if w[i]["w"]]
    txt = " ".join(w[i]["w"] for i in idx)
    fs = 76 if len(txt) < 26 else 64 if len(txt) < 44 else 54
    ks = chaves(c, idx)
    spans, js = [], []
    for i in idx:
        col = ORANGE if (i in ks and bg != YELLOW) else ("#b8260f" if i in ks else fg)
        spans.append(f'<span id="{cid}-p{i}" style="display:inline-block;background:{bg};color:{col};padding:14px 12px;margin:0 -1px 6px 0;transform-origin:0 50%;{extra}">{E(w[i]["w"].upper())}</span>')
        js.append(f'tl.fromTo("#{cid}-p{i}",{{opacity:0,scaleX:0.2}},{{opacity:1,scaleX:1,duration:0.12,ease:"power3.out"}},{max(0, T(i) - s - 0.03):.3f});')
    return (f'<div id="{cid}-chip" style="position:absolute;left:70px;top:{top}px;width:940px;font-family:Archivo Black;font-size:{fs}px;line-height:1.0;z-index:6;'
            f'filter:drop-shadow(0 14px 26px rgba(0,0,0,.45))" data-layout-allow-overflow data-layout-allow-overlap>{"".join(spans)}</div>'), js


def literal(texto, sid, top, left, width, cls, base, height, t0=0.1):
    linhas = [x.strip() for x in texto.strip('"').split("/")]
    fs = min(fit(" ".join(linhas).replace("*", ""), width, base, height), *[int(width / (0.74 * max(1, len(L.replace("*", ""))))) for L in linhas])
    body, js, y = [], [], top
    for q, L in enumerate(linhas):
        h = "".join(f'<span class="key">{E(p[1:-1])}</span>' if p.startswith("*") else E(p) for p in re.split(r"(\*[^*]+\*)", L))
        body.append(f'<div id="{sid}-l{q}" class="ln {cls}" style="top:{y}px;left:{left}px;width:{width}px;font-size:{fs}px;z-index:6">{h}</div>')
        js.append(f'tl.fromTo("#{sid}-l{q}",{{opacity:0,y:50}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{t0 + q * 0.22:.3f});')
        y += int(fs * 1.08)
    return "\n".join(body), js


def topo(c, cid):
    t = c["p"].get("topo")
    if not t:
        return "", []
    b = (f'<div id="{cid}-tp" style="position:absolute;left:70px;top:150px;padding:14px 22px;background:{RED};color:#fff;font-family:Archivo Black;'
         f'font-size:44px;letter-spacing:0.04em;z-index:12;transform-origin:0 50%;box-shadow:0 12px 30px rgba(0,0,0,.4)">{E(t)}</div>')
    return b, [f'tl.fromTo("#{cid}-tp",{{scaleX:0}},{{scaleX:1,duration:0.3,ease:"expo.out"}},0.05);']


def img_cover(cid, src, foco, dur):
    wimg = 3413
    left = -int((wimg - W_) * float(foco))
    return (f'<img id="{cid}-i" src="{src}" style="position:absolute;left:{left}px;top:0;height:{H_}px;width:{wimg}px;max-width:none" alt="">',
            [f'tl.fromTo("#{cid}-i",{{x:0,scale:1.0}},{{x:-120,scale:1.06,duration:{dur:.3f},ease:"none"}},0);'])


# ---------------- moldes ----------------
def m_foto(c, cid, s, e, idx):
    b, j = img_cover(cid, f"assets/img/{c['p']['img']}.jpg", c["p"].get("foco", 0.5), e - s)
    t, jt = tarja(c, cid, idx, s, 1180, YELLOW, "#111") if c["texto"] == "fala" else literal(c["texto"], cid + "w", 1180, 70, 940, "wh", 110, 400)
    return COR["preto"], b + t + '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 45%,rgba(0,0,0,.55) 100%);z-index:2"></div>', j + jt


def m_clipe(c, cid, s, e, idx):
    du = round(e - s, 3)
    rate = 1.0 if du <= 4.0 else round(max(0.7, 4.0 / du), 3)
    b = (f'<video id="{cid}-v" class="clip" src="assets/clips/{c["p"]["clip"]}.mp4" muted playsinline data-start="0" data-duration="{du}" data-playback-rate="{rate}" data-track-index="1" '
         f'style="position:absolute;left:0;top:0;width:{W_}px;height:{H_}px;object-fit:cover;z-index:1"></video>')
    t, jt = tarja(c, cid, idx, s, 1240, "#0b0b0b", "#fff", f"border-bottom:6px solid {ORANGE}")
    return COR["preto"], b + t, jt


def m_estudio(c, cid, s, e, idx):
    b = f'<div id="{cid}-c" class="card" style="left:120px;top:260px;width:840px;height:640px;z-index:4"><img src="assets/img/{c["p"]["img"]}.jpg" alt=""></div>'
    t, jt = palavras(c, cid + "w", idx, s, 1060, 60, 960, "c3d", 140, 620)
    j = [f'tl.fromTo("#{cid}-c",{{y:900,rotation:-12}},{{y:0,rotation:-4,duration:0.4,ease:"expo.out"}},0.03);',
         f'tl.to("#{cid}-c",{{rotation:-2,y:-14,duration:{max(0.2, e - s - 0.45):.3f},ease:"sine.inOut"}},0.43);']
    return COR["sweep"], b + t, j + jt


def m_objeto(c, cid, s, e, idx):
    t, jt = palavras(c, cid + "w", idx, s, 320, 50, 980, "c3d", 170, 560)
    t = t.replace("z-index:6", "z-index:3")
    oid = cid + "-o"
    b = f'<img id="{oid}" class="obj" src="assets/{c["p"]["obj"]}" style="left:140px;top:820px;width:800px;height:900px;object-fit:contain;z-index:5" alt="">'
    j = [f'tl.fromTo("#{oid}",{{y:600,scale:0.7,opacity:0}},{{y:0,scale:1,opacity:1,duration:0.4,ease:"expo.out"}},0.08);']
    if e - s > 0.8:
        j.append(f'tl.to("#{oid}",{{y:-24,rotation:2,duration:{e - s - 0.5:.3f},ease:"sine.inOut"}},0.48);')
    return COR[c["p"].get("cor", "noite")], t + b, jt + j


def m_preto(c, cid, s, e, idx):
    t, j = palavras(c, cid + "w", idx, s, 700, 70, 940, "wh", 120, 520)
    extra = ""
    if c["p"].get("fx") == "pedras":
        random.seed(c["n"])
        for q in range(26):
            x, sz, dl = random.randint(20, 1040), random.randint(12, 30), random.uniform(0, 0.9)
            extra += f'<div id="{cid}-s{q}" style="position:absolute;left:{x}px;top:-60px;width:{sz}px;height:{sz}px;border-radius:40%;background:#8d877c"></div>'
            j.append(f'tl.fromTo("#{cid}-s{q}",{{y:0}},{{y:2050,duration:{random.uniform(0.7, 1.2):.2f},ease:"power2.in"}},{dl:.2f});')
    return COR["preto"], extra + t, j


def m_carta(c, cid, s, e, idx):
    b = (f'<img src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-200px;top:0;width:1480px;height:{H_}px;object-fit:cover" alt="">'
         '<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 40%,rgba(40,20,5,.6) 100%)"></div>')
    t, j = palavras(c, cid + "w", idx, s, 620, 90, 900, "ink", 120, 700)
    return COR["ocre"], b + t, j


def m_numero(c, cid, s, e, idx):
    n = float(c["p"]["n"])
    dec = 1 if n != int(n) else 0
    suf = c["p"].get("suf", "")
    big = min(330, int(980 / (0.74 * max(1, len(f"{n:.{dec}f}{suf}")))))
    b = (f'<div id="{cid}-n" class="ln r3d" style="top:560px;left:0;width:{W_}px;font-size:{big}px;z-index:3">0{E(suf)}</div>')
    lab, jl = literal(c["texto"], cid + "w", 960, 60, 960, "c3d", 110, 300, t0=0.35)
    d = max(0.6, min(1.2, e - s - 0.4))
    upd = f'document.getElementById("{cid}-n").textContent={cid}c.v.toLocaleString("en-US",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}})+"{suf}"'
    j = [f'const {cid}c={{v:0}};', f'tl.to({cid}c,{{v:{n},duration:{d:.2f},ease:"power2.out",onUpdate:()=>{{{upd}}}}},0.08);',
         f'tl.fromTo("#{cid}-n",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},0.05);']
    return COR["sweep"], b + lab, j + jl


def m_fim(c, cid, s, e, idx):
    b = (f'<div id="{cid}-i" style="position:absolute;inset:-40px;background:repeating-linear-gradient(0deg,rgba(255,255,255,.04) 0 2px,transparent 2px 64px),repeating-linear-gradient(90deg,rgba(255,255,255,.04) 0 2px,transparent 2px 64px)"></div>'
         f'<div id="{cid}-c" class="card" style="left:90px;top:330px;width:900px;height:506px;z-index:4"><img src="assets/img/thumb.jpg" alt=""></div>')
    t, j = literal(c["texto"], cid + "w", 1000, 60, 960, "c3d", 120, 360, t0=0.3)
    j = [f'tl.fromTo("#{cid}-c",{{y:700,rotation:6}},{{y:0,rotation:-2,duration:0.45,ease:"expo.out"}},0.05);',
         f'tl.fromTo("#{cid}-i",{{scale:1.0}},{{scale:1.08,duration:{e - s:.3f},ease:"none"}},0);'] + j
    return COR["vinho"], b + t, j


MOLDE = {"foto": m_foto, "clipe": m_clipe, "estudio": m_estudio, "objeto": m_objeto, "preto": m_preto,
         "carta": m_carta, "numero": m_numero, "fim": m_fim}

# ---------------- cenas ----------------
comp = os.path.join(HERE, "compositions")
os.makedirs(comp, exist_ok=True)
for f in os.listdir(comp):
    os.remove(os.path.join(comp, f))
S, cues = [], []
for k, c in enumerate(cenas):
    cid = f"c{c['n']:02d}"
    if c["molde"] == "fim":
        s, e, idx = FALA_END, TOTAL, []
    else:
        s = 0.0 if k == 0 else round(T(c["i"]) - 0.08, 3)
        nxt = cenas[k + 1] if k + 1 < len(cenas) else None
        e = FALA_END if (nxt is None or nxt["molde"] == "fim") else round(T(nxt["i"]) - 0.08, 3)
        idx = list(range(c["i"], c["fim_i"]))
    bg, body, js = MOLDE[c["molde"]](c, cid, s, e, idx)
    tb, tj = topo(c, cid)
    dur = round(e - s, 3)
    pre, ov = [], ""
    tr = c["trans"]
    if tr == "flash":
        ov = f'<div id="{cid}-fx" class="ov" style="background:#fff"></div>'
        pre.append(f'tl.fromTo("#{cid}-fx",{{opacity:1}},{{opacity:0,duration:0.25,ease:"power2.out"}},0);')
    elif tr == "chicote":
        pre.append(f'tl.fromTo("#{cid}-tr",{{x:-380,filter:"blur(20px)"}},{{x:0,filter:"blur(0px)",duration:0.26,ease:"expo.out"}},0);')
    elif tr == "tremor":
        pre.append(f'tl.fromTo("#{cid}-tr",{{x:-14,y:8}},{{x:14,y:-8,duration:0.04,repeat:8,yoyo:true,ease:"none"}},0);')
        pre.append(f'tl.set("#{cid}-tr",{{x:0,y:0}},0.36);')
    elif tr == "zoom":
        pre.append(f'tl.fromTo("#{cid}-tr",{{scale:1.35,filter:"blur(12px)"}},{{scale:1.0,filter:"blur(0px)",duration:0.28,ease:"power3.out"}},0);')
    elif tr == "escurecer":
        ov = f'<div id="{cid}-fx" class="ov" style="background:#000"></div>'
        pre.append(f'tl.fromTo("#{cid}-fx",{{opacity:1}},{{opacity:0,duration:0.5,ease:"power1.out"}},0);')
    pre.append(f'tl.fromTo("#{cid}-cam",{{scale:1.0}},{{scale:1.05,duration:{max(0.1, dur):.3f},ease:"none"}},0);')
    doc = (f'<template>\n  <style>\n{CSS}\n#root{{background:{bg}}}\n  </style>\n'
           f'  <div id="root" data-composition-id="{cid}" data-width="{W_}" data-height="{H_}">\n    <div id="{cid}-tr" class="cam"><div id="{cid}-cam" class="cam">\n{body}\n    </div></div>\n    {tb}\n    <div class="vig"></div>\n    {ov}\n  </div>\n'
           f'  <script>\n      const tl = gsap.timeline({{ paused: true }});\n      ' + "\n      ".join(pre + js + tj) +
           f'\n      window.__timelines["{cid}"] = tl;\n  </script>\n</template>\n')
    open(os.path.join(comp, f"{cid}.html"), "w", encoding="utf-8").write(doc)
    S.append((cid, s, dur))
    if c["som"] != "—":
        cues.append((s + 0.02, c["som"]))

# ---------------- som ----------------
SFX = {"whoosh": ("sfx_001.mp3", 2.90, 0.20, 5.5), "impacto": ("sfx_002.mp3", 1.85, 0.32, 2.6),
       "clique": ("sfx_003.mp3", 0.05, 0.38, 0.4), "pedras": ("sfx_005.mp3", 0.80, 0.38, 3.4)}
aud = []
for n_, (t, kind) in enumerate(sorted(cues)):
    f, peak, vol, flen = SFX[kind]
    st, off = round(t - peak, 3), 0.0
    if st < 0:
        off, st = -st, 0.0
    du = min(flen - off, TOTAL - st)
    if du > 0.05:
        aud.append(f'<audio id="sx{n_:02d}" class="clip" src="assets/sfx/{f}" data-start="{st}" data-duration="{du:.3f}" data-media-start="{off:.3f}" data-volume="{vol}" data-track-index="{20 + n_ % 4}"></audio>')
random.seed(SHORT)
MSTART = {"S1": 300, "S2": 200, "S3": 120}.get(SHORT, 60)
hosts = [f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;z-index:1"></div>' for cid, st, du in S]
INDEX = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W_}, height={H_}" />
    <title>{TEMA.title()} short {SHORT}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W_}px; height: {H_}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W_}" data-height="{H_}">
{chr(10).join("      " + h for h in hosts)}
      <audio id="voice" class="clip" src="assets/audio/{VOZ}" data-start="{LEAD - SYNC:.3f}" data-duration="{VOZ_DUR - 0.01:.3f}" data-media-start="0" data-volume="1" data-track-index="10"></audio>
      <audio id="music" class="clip" src="assets/audio/musica-longa.mp3" data-start="0" data-duration="{TOTAL}" data-media-start="{MSTART}" data-volume="0.09" data-fade-in="0.4" data-fade-out="1.2" data-track-index="11"></audio>
{chr(10).join("      " + a for a in aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(INDEX)
rel = [f"{c['n']:>2} {s:6.2f}s {d:4.1f}s {c['molde']:8s} {c['trans']:9s} {c['som']:8s} | " + (" ".join(w[i]["w"] for i in range(c["i"], c["fim_i"])) if c["molde"] != "fim" else c["texto"])
       for c, (_, s, d) in zip(cenas, S)]
open(os.path.join(HERE, "tools", f"relatorio-{SHORT}.txt"), "w", encoding="utf-8").write("\n".join(rel) + "\n")
print(f"{SHORT}: duracao {TOTAL}s | fala {FALA_END}s | cenas {len(S)} | media {TOTAL / len(S):.2f}s | sfx {len(aud)} | avisos {len(av)}")
for a in av:
    print("  AVISO", a)
