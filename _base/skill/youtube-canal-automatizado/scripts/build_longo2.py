"""Vídeo longo v2 (1920x1080) montado A PARTIR DO ROTEIRO DE EDIÇÃO.

Uso:  python -I tools/build_longo2.py [ate_segundos]
Fonte única: episodios/ep03-constantinopla/roteiro-edicao-constantinopla.md (lido por tools/roteiro_edicao.py).
EP03 (11/11): mapa de Constantinopla em 1453 (muralhas, Corno de Ouro, a corrente, Gálata, Colunas Duplas; ações corrente,
rota:colina, ataque), paleta por capítulo nova e fundo da escolha configurável (img=). Herdado do EP02: carta diario/papel,
numerais de relógio (T–HH:MM), contador com texto e relógio do canto com a hora de cada capítulo.
Cada linha da tabela vira uma cena com o molde, a imagem, o texto, a transição e o som escritos lá. Nada é sorteado.
Grava tools/relatorio-edicao.txt (cena, tempo, âncora, molde, texto) para conferir que o vídeo seguiu o roteiro.
"""
import json, os, re, sys, html, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roteiro_edicao as RE

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNTIL = float(sys.argv[1]) if len(sys.argv) > 1 else 1e9
W_, H_ = 1920, 1080
E = html.escape
LEAD, SYNC = 0.25, 0.15
VSEED = 3  # versão 2 (14/11/2026): sementes novas = posições e movimentos novos (v1 = 0)
SELO = "VENETIAN<br>GALLEYS<br>1453"  # carimbo do diário (era "SHIP'S LOG 1883", herdado do EP02: anacronismo corrigido em 14/11)
RODAPE_PAPEL = "CHRONICLES OF THE SIEGE OF CONSTANTINOPLE · 1453"  # rodapé da carta papel (era o título do relatório do Krakatoa; corrigido em 14/11)
cenas, w = RE.carregar()
avisos = RE.avisos(cenas)
T = lambda i: round(w[i]["s"] + LEAD, 3)
TE = lambda i: round(w[i]["e"] + LEAD, 3)
tok = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())

ORANGE, RED, CREAM, YELLOW, STONE = "#ff6a00", "#e0301e", "#f3ead8", "#f6d84a", "#d9d3c7"
COR = {"ocre": "radial-gradient(ellipse at 50% 42%,#caa56b 0%,#8a6430 55%,#3d2a12 100%)",
       "cinza": "radial-gradient(ellipse at 50% 42%,#a3a39e 0%,#62625d 55%,#262624 100%)",
       "vinho": "radial-gradient(ellipse at 50% 42%,#6e161b 0%,#3d0a0d 60%,#140304 100%)",
       "noite": "radial-gradient(ellipse at 50% 40%,#1d2a44 0%,#0e1626 60%,#05080f 100%)",
       "brasa": "radial-gradient(ellipse at 50% 45%,#e8662a 0%,#a3300f 55%,#3a0d05 100%)",
       "enxofre": "radial-gradient(ellipse at 50% 42%,#c9b24a 0%,#7d6a1c 55%,#2b2408 100%)",
       "sweep": "radial-gradient(ellipse at 50% 42%,#f6f6f3 0%,#dcdcd8 55%,#9d9d99 100%)",
       "preto": "#050505",
       "pedra": "radial-gradient(ellipse at 50% 40%,#8f8a80 0%,#5d5850 60%,#2b2823 100%)"}
SECCOR = {0: "noite", 1: "ocre", 2: "ocre", 3: "cinza", 4: "vinho", 5: "noite", 6: "noite", 7: "brasa", 8: "brasa", 9: "brasa",
          10: "ocre", 11: "cinza", 12: "noite"}
EXC = "0 2px 0 #cdbfa6,0 4px 0 #b4a488,0 6px 0 #9b8a6d,0 8px 0 #7e6e54,0 16px 26px rgba(0,0,0,.55)"
EXR = "0 2px 0 #b8261a,0 4px 0 #9c1f15,0 6px 0 #801910,0 8px 0 #63120b,0 16px 26px rgba(0,0,0,.45)"
CSS = f"""#root{{position:absolute;inset:0;overflow:hidden}}
.cam{{position:absolute;inset:0;transform-origin:50% 48%}}
.ln{{position:absolute;text-align:center;font-family:'Archivo Black';text-transform:uppercase;letter-spacing:-0.02em;line-height:0.98}}
.wd{{display:inline-block;margin:0 0.16em 0 0}}
.c3d{{color:{CREAM};text-shadow:{EXC}}}
.r3d{{color:{RED};text-shadow:{EXR}}}
.wh{{color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.6)}}
.ink{{color:#141414}}
.key{{color:{ORANGE}}}
.keyy{{color:{YELLOW}}}
.serif{{font-family:'Playfair Display',serif;text-transform:none;font-style:italic;letter-spacing:0;font-weight:700}}
.cond{{font-family:'League Gothic';letter-spacing:0.02em}}
.obj{{position:absolute;filter:drop-shadow(0 30px 30px rgba(0,0,0,.5))}}
.card{{position:absolute;border:14px solid #fff;box-shadow:0 30px 60px rgba(0,0,0,.5);overflow:hidden;background:#222}}
.card img{{width:100%;height:100%;object-fit:cover}}
.full{{position:absolute;left:-90px;top:-50px;width:2100px;height:1180px;object-fit:cover;max-width:none}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 60%,rgba(0,0,0,.35) 100%);pointer-events:none}}
.ov{{position:absolute;inset:0;pointer-events:none;z-index:50}}"""

# ---------------- caminhos dos recursos ----------------
def img(code):
    return f"assets/img/{code}.jpg"


def objsrc(code):
    if re.match(r"^P\d", code):
        return f"assets/pers/{code}.png"
    return f"assets/el/{code}.png"


# ---------------- texto ----------------
def fit(text, width, base, height=720):
    ws = text.split() or ["X"]
    fs = base
    while fs > 34:
        cpl = width / (0.72 * fs)
        lines, cur = 1, 0
        for x in ws:
            L = len(x) + (1 if cur else 0)
            if cur + L > cpl and cur:
                lines, cur = lines + 1, len(x)
            else:
                cur += L
        if lines * fs * 1.0 <= height and max(len(x) for x in ws) <= cpl:
            return int(fs)
        fs -= 6
    return int(fs)


def chaves(c, idx):
    ks = c["p"].get("chave")
    if ks:
        alvo = {tok(x) for x in ks.split(",")}
        return {i for i in idx if tok(w[i]["w"]) in alvo}
    ks = [i for i in idx if re.search(r"\d", w[i]["w"])]
    if not ks:
        cand = [i for i in idx if len(tok(w[i]["w"])) >= 6]
        ks = [max(cand, key=lambda i: len(tok(w[i]["w"])))] if cand else []
    return set(ks[:1])


def entrada_js(sel, kind, t):
    t = max(0, t)
    if kind == "mascara":
        return f'tl.fromTo("{sel}",{{yPercent:110,opacity:1}},{{yPercent:0,duration:0.28,ease:"power3.out"}},{t:.3f});'
    if kind == "acender":
        return f'tl.fromTo("{sel}",{{opacity:0.22}},{{opacity:1,duration:0.22,ease:"power1.out"}},{t:.3f});'
    if kind == "pop":
        return f'tl.fromTo("{sel}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.2)"}},{t:.3f});'
    return f'tl.fromTo("{sel}",{{opacity:0,filter:"blur(14px)",scale:1.15}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.18,ease:"power3.out"}},{t:.3f});'


def fala(sid, c, idx, s, top, left, width, cls, base, height=720, keycls="key", entrada="desfoque", size=None, extra_style=""):
    idx = [i for i in idx if w[i]["w"]]
    txt = " ".join(w[i]["w"] for i in idx).upper()
    fs = size or fit(txt, width, base, height)
    ks = chaves(c, idx)
    spans, js = [], []
    for i in idx:
        k = keycls if i in ks else ""
        inner = E(w[i]["w"].upper())
        if entrada == "mascara":
            spans.append(f'<span class="wd" style="overflow:hidden;vertical-align:top"><span id="{sid}-{i}" class="{k}" style="display:inline-block">{inner}</span></span>')
        else:
            spans.append(f'<span id="{sid}-{i}" class="wd {k}">{inner}</span>')
        js.append(entrada_js(f"#{sid}-{i}", entrada, T(i) - s - 0.03))
    return (f'<div id="{sid}" class="ln {cls}" style="top:{top}px;left:{left}px;width:{width}px;font-size:{fs}px;z-index:6;{extra_style}" '
            f'data-layout-allow-overflow data-layout-allow-overlap>{" ".join(spans)}</div>'), js


def literal(sid, texto, top, left, width, cls, base, height=600, t0=0.05, entrada="desfoque", keycls="key", gap=0.22):
    linhas = [x.strip() for x in texto.strip('"').split("/")]
    plain = " ".join(linhas).replace("*", "")
    fs = fit(plain, width, base, height)
    fs = int(min([fs] + [width / (0.74 * max(1, len(L.replace("*", "")))) for L in linhas]))
    body, js = [], []
    y = top
    for q, L in enumerate(linhas):
        parts = re.split(r"(\*[^*]+\*)", L)
        h = "".join(f'<span class="{keycls}">{E(p[1:-1])}</span>' if p.startswith("*") else E(p) for p in parts)
        body.append(f'<div id="{sid}-l{q}" class="ln {cls}" style="top:{y}px;left:{left}px;width:{width}px;font-size:{fs}px;z-index:6">{h}</div>')
        js.append(entrada_js(f"#{sid}-l{q}", entrada, t0 + q * gap))
        y += int(fs * 1.05)
    return "\n".join(body), js, fs


def texto(c, sid, idx, s, top, left, width, cls, base, height=720, keycls="key", entrada="desfoque", **kw):
    tx = c["texto"]
    entrada = c["p"].get("entrada", entrada)
    if tx in ("—", ""):
        return "", []
    if tx == "fala":
        return fala(sid, c, idx, s, top, left, width, cls, base, height, keycls, entrada, **kw)
    b, j, _ = literal(sid, tx, top, left, width, cls, base, height, entrada=entrada, keycls=keycls)
    return b, j


def obj(id_, src, style, t, dur, frm="y:420,scale:0.7"):
    js = [f'tl.fromTo("#{id_}",{{{frm},opacity:0}},{{y:0,x:0,scale:1,rotation:0,opacity:1,duration:0.4,ease:"expo.out"}},{t:.3f});']
    if dur > t + 0.6:
        js.append(f'tl.to("#{id_}",{{y:-18,rotation:2,duration:{dur - t - 0.4:.3f},ease:"sine.inOut"}},{t + 0.4:.3f});')
    return f'<img id="{id_}" class="obj" src="{src}" style="{style}" alt="">', js


# ---------------- cena + transição ----------------
S = []


def scene(cid, start, end, bg, body, js, trans="corte", cam="push"):
    dur = round(end - start, 3)
    pre, ov = [], ""
    if trans == "flash":
        ov = f'<div id="{cid}-fx" class="ov" style="background:#fff"></div>'
        pre.append(f'tl.fromTo("#{cid}-fx",{{opacity:1}},{{opacity:0,duration:0.28,ease:"power2.out"}},0);')
    elif trans == "chicote":
        pre.append(f'tl.fromTo("#{cid}-tr",{{x:-420,filter:"blur(22px)"}},{{x:0,filter:"blur(0px)",duration:0.28,ease:"expo.out"}},0);')
    elif trans == "tremor":
        pre.append(f'tl.fromTo("#{cid}-tr",{{x:-14,y:8}},{{x:14,y:-8,duration:0.04,repeat:8,yoyo:true,ease:"none"}},0);')
        pre.append(f'tl.set("#{cid}-tr",{{x:0,y:0}},0.36);')
    elif trans == "cinza":
        ov = (f'<div id="{cid}-fx" class="ov" style="left:-60%;width:220%;background:linear-gradient(90deg,rgba(40,40,38,0) 0%,rgba(40,40,38,.95) 30%,rgba(70,68,64,.95) 50%,rgba(40,40,38,.95) 70%,rgba(40,40,38,0) 100%)"></div>')
        pre.append(f'tl.fromTo("#{cid}-fx",{{xPercent:-10}},{{xPercent:60,duration:0.6,ease:"power2.inOut"}},0);')
    elif trans == "queimar":
        ov = f'<div id="{cid}-fx" class="ov" style="background:radial-gradient(circle at 50% 55%,rgba(0,0,0,0) 0%,rgba(0,0,0,0) 38%,rgba(255,120,30,.95) 41%,#000 46%)"></div>'
        pre.append(f'tl.fromTo("#{cid}-fx",{{scale:0.2}},{{scale:3.2,duration:0.7,ease:"power2.in"}},0);')
        pre.append(f'tl.set("#{cid}-fx",{{opacity:0}},0.71);')
    elif trans == "zoom":
        pre.append(f'tl.fromTo("#{cid}-tr",{{scale:1.4,filter:"blur(12px)"}},{{scale:1.0,filter:"blur(0px)",duration:0.3,ease:"power3.out"}},0);')
    elif trans == "escurecer":
        ov = f'<div id="{cid}-fx" class="ov" style="background:#000"></div>'
        pre.append(f'tl.fromTo("#{cid}-fx",{{opacity:1}},{{opacity:0,duration:0.6,ease:"power1.out"}},0);')
    # a transição anima o invólucro #-tr; a câmera (#-cam) só faz o empurrão: nunca 2 tweens no mesmo elemento
    if cam == "push":
        pre.append(f'tl.fromTo("#{cid}-cam",{{scale:1.0}},{{scale:1.05,duration:{max(0.1, dur):.3f},ease:"none"}},0);')
    elif cam == "lento":
        pre.append(f'tl.fromTo("#{cid}-cam",{{scale:1.0,x:0}},{{scale:1.04,x:-30,duration:{max(0.1, dur):.3f},ease:"none"}},0);')
    doc = (f'<template>\n  <style>\n{CSS}\n#root{{background:{bg}}}\n  </style>\n'
           f'  <div id="root" data-composition-id="{cid}" data-width="{W_}" data-height="{H_}">\n    <div id="{cid}-tr" class="cam"><div id="{cid}-cam" class="cam">\n{body}\n    </div></div>\n    <div class="vig"></div>\n    {ov}\n  </div>\n'
           f'  <script>\n      const tl = gsap.timeline({{ paused: true }});\n      ' + "\n      ".join(pre + js) +
           f'\n      window.__timelines["{cid}"] = tl;\n  </script>\n</template>\n')
    open(os.path.join(HERE, "compositions", f"{cid}.html"), "w", encoding="utf-8").write(doc)
    S.append((cid, start, dur))



def tarja_fala(cid, idx, s, left, top, fs, bg, fg, extra=""):
    """Tarja que cresce palavra por palavra, cada palavra no instante em que é falada."""
    idx = [i for i in idx if w[i]["w"]]
    spans, js = [], []
    for i in idx:
        spans.append(f'<span id="{cid}-p{i}" style="display:inline-block;background:{bg};color:{fg};padding:14px 13px;margin:0 -1px 6px 0;transform-origin:0 50%;{extra}">{E(w[i]["w"].upper())}</span>')
        js.append(f'tl.fromTo("#{cid}-p{i}",{{opacity:0,scaleX:0.2}},{{opacity:1,scaleX:1,duration:0.12,ease:"power3.out"}},{max(0, T(i) - s - 0.03):.3f});')
    body = (f'<div id="{cid}-chip" style="position:absolute;left:{left}px;top:{top}px;max-width:1500px;font-family:Archivo Black;font-size:{fs}px;line-height:1.0;z-index:6;'
            f'filter:drop-shadow(0 14px 26px rgba(0,0,0,.45))" data-layout-allow-overflow data-layout-allow-overlap>{"".join(spans)}</div>')
    return body, js

# ---------------- moldes ----------------
def m_estudio(c, cid, s, e, idx, cor):
    lado = c["p"].get("lado", "esq")
    left = lado == "esq"
    body = (f'<div id="{cid}-c" class="card" style="left:{110 if left else 1010}px;top:150px;width:800px;height:760px;z-index:4">'
            f'<img src="{img(c["p"]["img"])}" alt=""></div>')
    t, j = texto(c, cid + "w", idx, s, 200, 1010 if left else 90, 820, "ink", 190, 680)
    j = [f'tl.fromTo("#{cid}-c",{{y:700,rotation:{-12 if left else 12}}},{{y:0,rotation:{-4 if left else 4},duration:0.4,ease:"expo.out"}},0.05);',
         f'tl.to("#{cid}-c",{{rotation:{-2 if left else 2},y:-10,duration:{max(0.2, e - s - 0.5):.3f},ease:"sine.inOut"}},0.45);'] + j
    return COR["sweep"], body + t, j


def m_etiqueta(c, cid, s, e, idx, cor):
    fx, fy = [float(v) for v in c["p"].get("foco", "0.5,0.5").split(",")]
    lab = " ".join(w[i]["w"].upper() for i in idx if w[i]["w"]) if c["texto"] == "fala" else c["texto"].strip('"').replace("/", " ").replace("*", "")
    fs = 78 if len(lab) < 30 else 64 if len(lab) < 46 else 52
    body = (f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" style="transform-origin:{fx * 100:.0f}% {fy * 100:.0f}%" alt="">'
            f'<div id="{cid}-chip" style="position:absolute;left:110px;top:800px;max-width:1400px;padding:22px 30px;background:{YELLOW};box-shadow:0 18px 40px rgba(0,0,0,.45);'
            f'font-family:\'Archivo Black\';font-size:{fs}px;line-height:1.05;color:#111;transform-origin:0 50%;z-index:6"><span id="{cid}-txt" style="display:inline-block">{E(lab)}</span></div>')
    t_in = max(0, T(idx[0]) - s) if idx else 0.1
    typ = max(0.35, (TE(idx[-1]) - T(idx[0])) if (idx and c["texto"] == "fala") else 0.6)
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.0}},{{scale:1.14,duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-chip",{{scaleX:0}},{{scaleX:1,duration:0.25,ease:"expo.out"}},{max(0, t_in - 0.1):.3f});',
         f'tl.fromTo("#{cid}-txt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{typ:.3f},ease:"steps({max(1, len(lab))})"}},{t_in:.3f});']
    if c["texto"] == "fala" and idx:
        tb, tj = tarja_fala(cid, idx, s, 110, 770 if fs >= 64 else 740, fs, YELLOW, "#111")
        body = body[:body.index(f'<div id="{cid}-chip"')] + tb
        j = j[:1] + tj
    return COR["preto"], body, j


def m_objeto(c, cid, s, e, idx, cor):
    src = objsrc(c["p"]["obj"])
    t, j = texto(c, cid + "w", idx, s, 110, 160, 1600, "c3d", 200, 560, keycls="keyy")
    t = t.replace("z-index:6", "z-index:3")
    o, jo = obj(cid + "-o", src, "left:50%;margin-left:-280px;top:520px;width:560px;z-index:5", 0.15, e - s)
    return COR[c["p"].get("cor", cor)], t + "\n" + o, j + jo


def m_preto(c, cid, s, e, idx, cor):
    t, j = texto(c, cid + "w", idx, s, 450, 180, 1560, "wh", 104, 300)
    extra = ""
    fx = c["p"].get("fx", "nada")
    random.seed(c["n"] + VSEED)
    if fx == "pedras":
        for q in range(30):
            x, sz, dl = random.randint(20, 1900), random.randint(10, 28), random.uniform(0, 1.0)
            extra += f'<div id="{cid}-s{q}" style="position:absolute;left:{x}px;top:-60px;width:{sz}px;height:{sz}px;border-radius:40%;background:#8d877c"></div>'
            j.append(f'tl.fromTo("#{cid}-s{q}",{{y:0}},{{y:1200,duration:{random.uniform(0.6, 1.1):.2f},ease:"power2.in"}},{dl:.2f});')
    elif fx == "brasas":
        for q in range(24):
            x, sz, dl = random.randint(20, 1900), random.randint(4, 10), random.uniform(0, 1.2)
            extra += f'<div id="{cid}-s{q}" style="position:absolute;left:{x}px;top:1100px;width:{sz}px;height:{sz}px;border-radius:50%;background:#ff8a2a;box-shadow:0 0 12px #ff6a00"></div>'
            j.append(f'tl.fromTo("#{cid}-s{q}",{{y:0,opacity:1}},{{y:-{random.randint(500, 1100)},x:{random.randint(-80, 80)},opacity:0,duration:{random.uniform(1.4, 2.6):.2f},ease:"power1.out"}},{dl:.2f});')
    return COR["preto"], extra + t, j


def m_clipe(c, cid, s, e, idx, cor):
    du = round(e - s, 3)
    rate = 1.0 if du <= 4.0 else round(max(0.7, 4.0 / du), 3)
    lab = " ".join(w[i]["w"].upper() for i in idx if w[i]["w"]) if c["texto"] == "fala" else c["texto"].strip('"').replace("*", "")
    body = (f'<video id="{cid}-v" class="clip" src="assets/clips/{c["p"]["clip"]}.mp4" muted playsinline data-start="0" data-duration="{du}" data-playback-rate="{rate}" data-track-index="1" '
            f'style="position:absolute;left:0;top:0;width:{W_}px;height:{H_}px;object-fit:cover;z-index:1"></video>'
            f'<div id="{cid}-chip" style="position:absolute;left:110px;top:840px;max-width:1400px;padding:18px 26px;background:#0b0b0b;color:#fff;font-family:\'Archivo Black\';font-size:58px;line-height:1.05;z-index:6;transform-origin:0 50%;border-left:10px solid {ORANGE}">'
            f'<span id="{cid}-txt" style="display:inline-block">{E(lab)}</span></div>')
    t_in = max(0, T(idx[0]) - s) if idx else 0.1
    j = [f'tl.fromTo("#{cid}-chip",{{scaleX:0}},{{scaleX:1,duration:0.25,ease:"expo.out"}},{max(0, t_in - 0.1):.3f});',
         f'tl.fromTo("#{cid}-txt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{max(0.35, TE(idx[-1]) - T(idx[0])) if idx else 0.6:.3f},ease:"steps({max(1, len(lab))})"}},{t_in:.3f});']
    if c["texto"] == "fala" and idx:
        tb, tj = tarja_fala(cid, idx, s, 110, 820, 58, "#0b0b0b", "#fff", f"border-bottom:6px solid {ORANGE}")
        body = body[:body.index(f'<div id="{cid}-chip"')] + tb
        j = tj
    return COR["preto"], body, j


def m_respiro(c, cid, s, e, idx, cor):
    linha = c["p"].get("linha", "")
    body = f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" alt="">'
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.0,x:0}},{{scale:1.07,x:-50,duration:{e - s:.3f},ease:"none"}},0);']
    if linha:
        body += (f'<div id="{cid}-l" style="position:absolute;left:110px;bottom:110px;font-family:\'Archivo Black\';font-size:44px;letter-spacing:0.08em;color:#fff;'
                 f'text-shadow:0 4px 20px rgba(0,0,0,.8);z-index:6">{E(linha)}</div>'
                 f'<div id="{cid}-b" style="position:absolute;left:110px;bottom:92px;width:120px;height:6px;background:{ORANGE};z-index:6;transform-origin:0 50%"></div>')
        j += [f'tl.fromTo("#{cid}-l",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.6,ease:"power2.out"}},0.4);',
              f'tl.fromTo("#{cid}-b",{{scaleX:0}},{{scaleX:1,duration:0.5,ease:"power2.out"}},0.6);']
    return COR["preto"], body, j


def m_carta(c, cid, s, e, idx, cor):
    fundo = c["p"].get("fundo", "papiro")
    titulo = c["p"].get("titulo", "")
    if fundo == "diario":
        # página de diário de bordo: papel amarelado, pauta azul, margem vermelha, carimbo do navio
        pauta = "".join(f'<div style="position:absolute;left:0;right:0;top:{y}px;height:2px;background:rgba(60,90,140,.28)"></div>' for y in range(170, 1000, 64))
        base = (f'<img id="{cid}-bg" src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-40px;top:-40px;width:2000px;height:1160px;object-fit:cover;filter:sepia(.35) brightness(1.05)" alt="">'
                f'<div style="position:absolute;inset:0;z-index:1">{pauta}</div>'
                f'<div style="position:absolute;left:290px;top:0;bottom:0;width:3px;background:rgba(170,40,40,.55);z-index:1"></div>'
                f'<div id="{cid}-st" style="position:absolute;right:120px;bottom:90px;width:230px;height:230px;border:6px double rgba(120,30,30,.55);border-radius:50%;z-index:2;'
                f'display:flex;align-items:center;justify-content:center;transform:rotate(-14deg);font-family:\'League Gothic\';font-size:40px;line-height:1.05;color:rgba(120,30,30,.6);text-align:center">{SELO}</div>'
                f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 50%,rgba(40,20,5,.5) 100%);z-index:1"></div>')
        ink, tcol = "#1f1a3a", "#7a1d1d"
    elif fundo == "papel":
        # página impressa do relatório de 1888: papel claro, filetes, cabeçalho serifado
        base = (f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,#f2ead6 0%,#e2d6b8 70%,#bfae88 100%)"></div>'
                f'<div style="position:absolute;left:250px;right:250px;top:150px;height:3px;background:#2a2418;z-index:1"></div>'
                f'<div style="position:absolute;left:250px;right:250px;top:158px;height:1px;background:#2a2418;z-index:1"></div>'
                f'<div style="position:absolute;left:250px;right:250px;bottom:120px;height:1px;background:#2a2418;z-index:1"></div>'
                f'<div class="ln serif" style="bottom:70px;left:0;width:1920px;font-size:30px;color:#4a4030;font-style:normal;letter-spacing:0.2em">{RODAPE_PAPEL}</div>')
        ink, tcol = "#1a160e", "#2a2418"
    elif fundo == "papiro":
        base = (f'<img id="{cid}-bg" src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-40px;top:-40px;width:2000px;height:1160px;object-fit:cover" alt="">'
                f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 45%,rgba(40,20,5,.55) 100%)"></div>')
        ink, tcol = "#2a1a0c", "#6b1418"
    else:
        base = (f'<div style="position:absolute;inset:0;background:linear-gradient(135deg,#3b2414,#1e120a)"></div>'
                f'<div id="{cid}-tab" style="position:absolute;left:260px;top:120px;width:1400px;height:840px;background:#5a3a1f;border-radius:10px;box-shadow:0 30px 60px rgba(0,0,0,.6);z-index:2">'
                f'<div style="position:absolute;left:40px;top:40px;right:40px;bottom:40px;background:radial-gradient(ellipse at 40% 40%,#2f2a1c,#14110a);border-radius:4px"></div></div>')
        ink, tcol = "#e8d9b0", "#d9a441"
    head = f'<div id="{cid}-h" class="ln cond" style="top:190px;left:0;width:1920px;font-size:58px;color:{tcol};z-index:5">{E(titulo)}</div>' if titulo else ""
    t, j = texto(c, cid + "w", idx, s, 330, 360, 1200, "serif", 92, 560, entrada="mascara")
    t = t.replace('class="ln serif"', f'class="ln serif" ').replace("z-index:6", f"z-index:6;color:{ink}")
    j = ([f'tl.fromTo("#{cid}-h",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.5,ease:"power2.out"}},0.05);'] if titulo else []) + j
    if fundo == "cera":
        j.insert(0, f'tl.fromTo("#{cid}-tab",{{y:80,rotation:-2}},{{y:0,rotation:0,duration:0.45,ease:"expo.out"}},0);')
    if fundo == "diario":
        j.insert(0, f'tl.fromTo("#{cid}-st",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.25,ease:"power3.in"}},0.5);')
    return COR["preto"], base + head + t, j


def m_inscricao(c, cid, s, e, idx, cor):
    pal = c["p"]["palavra"]
    fs = min(330, int(1800 / (0.72 * len(pal))))
    src = objsrc(c["p"].get("pers") or c["p"].get("obj"))
    sub = c["p"].get("sub", "")
    body = (f'<div style="position:absolute;inset:0;background:{COR["pedra"]}"></div>'
            f'<div id="{cid}-pw" class="ln" style="top:{300 - fs // 4}px;left:0;width:1920px;font-size:{fs}px;color:#bdb6a8;'
            f'text-shadow:-2px -2px 0 rgba(0,0,0,.55),2px 2px 0 rgba(255,255,255,.25);letter-spacing:0.06em;z-index:2">{E(pal)}</div>')
    if c["p"].get("pers"):
        o, jo = obj(cid + "-o", src, "left:50%;margin-left:-300px;top:260px;height:880px;z-index:4", 0.35, e - s, frm="y:200,scale:0.9")
    else:  # navio recortado: largo, apoiado embaixo
        o, jo = obj(cid + "-o", src, "left:50%;margin-left:-620px;top:430px;width:1240px;z-index:4", 0.35, e - s, frm="x:-300,scale:0.9")
    body += o
    if sub:
        body += f'<div id="{cid}-sub" class="ln cond" style="top:120px;left:0;width:1920px;font-size:46px;color:{ORANGE};z-index:5">{E(sub)}</div>'
    t, j = texto(c, cid + "w", idx, s, 900, 260, 1400, "wh", 60, 140)
    j = [f'tl.fromTo("#{cid}-pw",{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:0.6,ease:"power2.out"}},0.05);'] + jo + \
        ([f'tl.fromTo("#{cid}-sub",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.4}},0.5);'] if sub else []) + j
    return COR["pedra"], body + t, j


HORAS = {}  # seção -> "T–HH:MM" (vem da cena numerais de cada capítulo; usado no relógio do canto)


def m_numerais(c, cid, s, e, idx, cor):
    """Placa de horário: T– fixo + 4 dígitos que rolam (cada coluna 0–9) até a hora do capítulo."""
    hora = c["p"]["hora"]
    HORAS.setdefault(c["sec"], hora)
    dig = re.sub(r"\D", "", hora).zfill(4)[-4:]
    CW, CH, FS = 190, 260, 230
    x0 = 960 - (CW * 4 + 60 + 260) // 2
    cells = [f'<div class="ln" style="position:absolute;left:{x0}px;top:240px;width:260px;height:{CH}px;line-height:{CH}px;font-size:{FS}px;color:{ORANGE};font-family:\'League Gothic\';z-index:4">T–</div>']
    j = []
    x = x0 + 260
    for q, d in enumerate(dig):
        if q == 2:
            cells.append(f'<div class="ln" style="position:absolute;left:{x}px;top:240px;width:60px;height:{CH}px;line-height:{CH - 20}px;font-size:{FS}px;color:{CREAM};font-family:\'League Gothic\';z-index:4">:</div>')
            x += 60
        col = "".join(f'<div style="height:{CH}px;line-height:{CH}px">{n}</div>' for n in list(range(10)) + [0, 1, 2])
        cells.append(f'<div style="position:absolute;left:{x}px;top:240px;width:{CW - 14}px;height:{CH}px;overflow:hidden;background:linear-gradient(#1b1b1b 0 49.6%,#000 49.6% 50.4%,#161616 50.4%);border-radius:14px;'
                     f'box-shadow:0 18px 40px rgba(0,0,0,.6),inset 0 2px 0 rgba(255,255,255,.08);z-index:3">'
                     f'<div id="{cid}-d{q}" class="ln" style="position:absolute;left:0;top:0;width:{CW - 14}px;font-size:{FS}px;color:{CREAM};font-family:\'League Gothic\'">{col}</div></div>')
        k = int(d)
        voltas = k + 10 if k < 3 else k  # a coluna tem 0–9 e depois 0,1,2: dígitos baixos rolam uma volta inteira
        j.append(f'tl.fromTo("#{cid}-d{q}",{{y:0}},{{y:{-voltas * CH},duration:{0.7 + q * 0.12:.2f},ease:"power3.out"}},{0.05 + q * 0.05:.2f});')
        x += CW
    body = "".join(cells) + (
        f'<div id="{cid}-sub" class="ln" style="top:600px;left:0;width:1920px;font-size:{min(80, int(1700 / (0.72 * max(8, len(c["p"].get("sub", ""))))))}px;color:{CREAM};z-index:4">{E(c["p"].get("sub", ""))}</div>')
    j.append(f'tl.fromTo("#{cid}-sub",{{opacity:0,y:30,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.35}},0.9);')
    if c["texto"] not in ("—", ""):
        t, jt, _ = literal(cid + "w", c["texto"], 860, 0, 1920, "wh", 52, 80, t0=1.2)
        body += t
        j += jt
    return COR["preto"], body, j


def m_selecao(c, cid, s, e, idx, cor):
    t, j = fala(cid + "w", c, idx, s, 0, 0, 1300, "wh", 96, 500, extra_style="position:relative;display:inline-block")
    corners = "".join(f'<div id="{cid}-k{q}" style="position:absolute;{a};width:26px;height:26px;background:#fff;box-shadow:0 0 10px rgba(255,255,255,.6)"></div>'
                      for q, a in enumerate(["left:-40px;top:-40px", "right:-40px;top:-40px", "left:-40px;bottom:-40px", "right:-40px;bottom:-40px"]))
    lines = (f'<div id="{cid}-bx" style="position:absolute;left:-28px;top:-28px;right:-28px;bottom:-28px;border:2px solid rgba(255,255,255,.85)"></div>')
    body = (f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" style="filter:blur(6px) brightness(.42)" alt="">'
            f'<div style="position:absolute;left:310px;top:0;width:1300px;height:1080px;display:flex;align-items:center;justify-content:center;z-index:6">'
            f'<div id="{cid}-wrap" style="position:relative;display:inline-block">{t.replace("position:absolute;", "", 0)}{lines}{corners}</div></div>')
    body = body.replace(f'id="{cid}w" class="ln wh" style="top:0px;left:0px;width:1300px;', f'id="{cid}w" class="ln wh" style="position:relative;max-width:1300px;')
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.08}},{{scale:1.0,duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-bx",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.3,ease:"expo.out"}},0.2);'] + \
        [f'tl.fromTo("#{cid}-k{q}",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)"}},{0.25 + q * 0.04:.2f});' for q in range(4)] + j
    return COR["preto"], body, j


def m_tarja(c, cid, s, e, idx, cor):
    if c["texto"] == "fala":
        idx2 = [i for i in idx if w[i]["w"]]
        txt = " ".join(w[i]["w"].upper() for i in idx2)
        fs = fit(txt, 1400, 84, 420)
        ks = chaves(c, idx2)
        spans, j = [], []
        for i in idx2:
            k = "key" if i in ks else ""
            spans.append(f'<span class="wd" style="position:relative"><span id="{cid}-{i}" class="{k}">{E(w[i]["w"].upper())}</span>'
                         f'<span id="{cid}-b{i}" style="position:absolute;left:-6px;right:-6px;top:6%;bottom:6%;background:#fff;transform-origin:0 50%"></span></span>')
            t = max(0, T(i) - s - 0.06)
            j += [f'tl.set("#{cid}-{i}",{{opacity:0}},0);', f'tl.set("#{cid}-b{i}",{{scaleX:0}},0);',
                  f'tl.fromTo("#{cid}-b{i}",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:0.08,ease:"none"}},{t:.3f});',
                  f'tl.set("#{cid}-{i}",{{opacity:1}},{t + 0.08:.3f});',
                  f'tl.set("#{cid}-b{i}",{{transformOrigin:"100% 50%"}},{t + 0.08:.3f});',
                  f'tl.to("#{cid}-b{i}",{{scaleX:0,duration:0.1,ease:"none"}},{t + 0.08:.3f});']
        t = f'<div id="{cid}w" class="ln wh" style="top:{540 - fs}px;left:260px;width:1400px;font-size:{fs}px;z-index:6">{" ".join(spans)}</div>'
    else:
        t, j, _ = literal(cid + "w", c["texto"], 470, 160, 1600, "wh", 96, 200)
    body = f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" style="filter:blur(8px) brightness(.38)" alt="">' + t
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.0}},{{scale:1.08,duration:{e - s:.3f},ease:"none"}},0);'] + j
    return COR["preto"], body, j


def m_colagem(c, cid, s, e, idx, cor):
    imgs = c["p"]["imgs"].split(",")
    ks = sorted(chaves(c, idx)) if c["p"].get("chave") else []
    times = [max(0.1, T(i) - s - 0.1) for i in ks][:len(imgs)]
    while len(times) < len(imgs):
        times.append(0.15 + 0.5 * len(times))
    pos = [(180, 330, -9), (760, 270, 6), (1240, 360, -4)]
    body = (f'<img src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-40px;top:-40px;width:2000px;height:1160px;object-fit:cover" alt="">'
            f'<div style="position:absolute;inset:0;background:rgba(30,15,5,.35)"></div>')
    j = []
    for q, im in enumerate(imgs[:3]):
        x, y, r = pos[q]
        body += f'<div id="{cid}-c{q}" class="card" style="left:{x}px;top:{y}px;width:540px;height:400px;z-index:{3 + q}"><img src="{img(im)}" alt=""></div>'
        j.append(f'tl.fromTo("#{cid}-c{q}",{{y:-900,rotation:{r * 3}}},{{y:0,rotation:{r},duration:0.4,ease:"back.out(1.4)"}},{times[q]:.3f});')
    t, jt = texto(c, cid + "w", idx, s, 80, 160, 1600, "wh", 80, 200)
    return COR["preto"], body + t, j + jt


def m_flutuantes(c, cid, s, e, idx, cor):
    objs = c["p"]["objs"].split(",")
    grid = "repeating-linear-gradient(0deg,rgba(255,255,255,.06) 0 2px,transparent 2px 80px),repeating-linear-gradient(90deg,rgba(255,255,255,.06) 0 2px,transparent 2px 80px),#0d0d0f"
    pos = [(140, 140), (1500, 120), (180, 640), (1480, 620)]
    body, j = "", []
    for q, o in enumerate(objs[:4]):
        x, y = pos[q]
        body += f'<img id="{cid}-o{q}" class="obj" src="{objsrc(o)}" style="left:{x}px;top:{y}px;height:360px;z-index:3;filter:grayscale(.6) drop-shadow(0 20px 30px rgba(0,0,0,.6))" alt="">'
        j += [f'tl.fromTo("#{cid}-o{q}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(1.6)"}},{0.1 + q * 0.12:.2f});',
              f'tl.to("#{cid}-o{q}",{{y:{-20 if q % 2 else 20},rotation:{3 if q % 2 else -3},duration:{max(0.3, e - s - 0.6):.3f},ease:"sine.inOut"}},0.6);']
    t, jt = texto(c, cid + "w", idx, s, 440, 460, 1000, "wh", 110, 260)
    return grid, body + t, j + jt


def m_busto_nuvem(c, cid, s, e, idx, cor):
    src = objsrc(c["p"]["obj"])
    titulo = c["p"].get("titulo", "")
    puffs, j = "", []
    random.seed(c["n"] + 99 + VSEED)
    puffs += f'<div id="{cid}-glow" style="position:absolute;left:760px;top:330px;width:400px;height:160px;border-radius:50%;background:radial-gradient(ellipse,rgba(255,120,30,.85) 0%,rgba(255,80,20,.35) 45%,rgba(0,0,0,0) 70%);z-index:3"></div>'
    j.append(f'tl.fromTo("#{cid}-glow",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.6}},0.3);')
    for q in range(14):
        x, y, r = 960 + random.randint(-240, 240), 400 - q * 16, random.randint(120, 220)
        puffs += f'<div id="{cid}-p{q}" style="position:absolute;left:{x - r}px;top:{y - r}px;width:{2 * r}px;height:{2 * r}px;border-radius:50%;background:radial-gradient(circle,rgba(150,140,130,1) 0%,rgba(95,88,80,.95) 40%,rgba(50,44,40,.6) 60%,rgba(40,34,30,0) 72%);z-index:3"></div>'
        j.append(f'tl.fromTo("#{cid}-p{q}",{{scale:0.1,y:160,opacity:0}},{{scale:1,y:-{random.randint(60, 180)},opacity:1,duration:{1.0 + q * 0.1:.2f},ease:"power2.out"}},{0.25 + q * 0.08:.2f});')
    body = (f'<div id="{cid}-tt" class="ln cond" style="top:60px;left:0;width:1920px;font-size:70px;color:{CREAM};z-index:6">{E(titulo)}</div>'
            f'<img id="{cid}-o" class="obj" src="{src}" style="left:50%;margin-left:-230px;top:360px;height:600px;z-index:4;filter:grayscale(1) contrast(1.1) drop-shadow(0 30px 30px rgba(0,0,0,.6))" alt="">' + puffs)
    t, jt = texto(c, cid + "w", idx, s, 975, 260, 1400, "wh", 50, 90)
    j = [f'tl.fromTo("#{cid}-tt",{{opacity:0}},{{opacity:1,duration:0.4}},0.1);', f'tl.fromTo("#{cid}-o",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"expo.out"}},0.05);'] + j + jt
    return COR["vinho"], body + t, j


def m_vista_cima(c, cid, s, e, idx, cor):
    tex = c["p"]["textura"]
    body = (f'<img id="{cid}-i" class="full" src="{img(tex)}" alt="">'
            f'<svg style="position:absolute;left:560px;top:140px;width:800px;height:800px;z-index:3;overflow:visible" viewBox="-400 -400 800 800">'
            f'<circle id="{cid}-r" r="360" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="4" stroke-dasharray="14 14"/></svg>'
            f'<div id="{cid}-g" style="position:absolute;left:1120px;top:120px;width:700px;padding:30px 34px;background:rgba(20,20,20,.62);border:2px solid rgba(255,255,255,.35);border-radius:22px;z-index:6;box-shadow:0 20px 50px rgba(0,0,0,.5)"></div>')
    t, j = texto(c, cid + "w", idx, s, 150, 1150, 640, "wh", 64, 340, entrada="acender")
    t = t.replace('class="ln wh"', 'class="ln wh" ').replace("text-align:center", "")
    t = t.replace(f'id="{cid}w" class="ln wh"', f'id="{cid}w" class="ln wh" data-x="1"').replace('style="top:150px;left:1150px', 'style="text-align:left;top:150px;left:1150px')
    j = [f'tl.fromTo("#{cid}-i",{{rotation:0,scale:1.02}},{{rotation:3,scale:1.1,duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-r",{{rotation:0,svgOrigin:"0 0"}},{{rotation:120,svgOrigin:"0 0",duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-g",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},0.1);'] + j
    return COR["preto"], body + t, j


def m_acender(c, cid, s, e, idx, cor):
    titulo = c["p"].get("titulo", "")
    bgc = COR[c["p"].get("cor", "vinho")]
    head = f'<div id="{cid}-tt" class="ln cond" style="top:250px;left:0;width:1920px;font-size:64px;color:{ORANGE};z-index:6">{E(titulo)}</div>' if titulo else ""
    t, j = texto(c, cid + "w", idx, s, 380, 260, 1400, "wh", 96, 440, entrada="acender")
    j = ([f'tl.fromTo("#{cid}-tt",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.5,ease:"power2.out"}},0.05);'] if titulo else []) + j
    return bgc, head + t, j


def m_gigante(c, cid, s, e, idx, cor):
    pal = c["p"]["palavra"]
    fs = min(760, int(2400 / (0.62 * max(1, len(pal)))))
    bgc = COR[c["p"].get("cor", cor)]
    body = f'<div id="{cid}-g" class="ln r3d" style="top:{max(-60, 330 - int(fs * 0.62))}px;left:-200px;width:2320px;font-size:{fs}px;z-index:2;letter-spacing:-0.04em">{E(pal)}</div>'
    j = [f'tl.fromTo("#{cid}-g",{{scale:1.3,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"expo.out"}},0.02);',
         f'tl.to("#{cid}-g",{{scale:1.06,duration:{max(0.2, e - s - 0.4):.3f},ease:"none"}},0.4);']
    if c["p"].get("pers"):
        o, jo = obj(cid + "-o", objsrc(c["p"]["pers"]), "left:50%;margin-left:-170px;top:300px;height:760px;z-index:4", 0.2, e - s, frm="y:240,scale:0.9")
    else:
        o = f'<div id="{cid}-o" class="card" style="left:700px;top:400px;width:520px;height:350px;z-index:4"><img src="{img(c["p"]["img"])}" alt=""></div>'
        jo = [f'tl.fromTo("#{cid}-o",{{y:500,rotation:8}},{{y:0,rotation:-3,duration:0.4,ease:"expo.out"}},0.15);']
    t, jt = texto(c, cid + "w", idx, s, 920, 260, 1400, "wh", 84, 130)
    return bgc, body + o + t, j + jo + jt


# mapa de Constantinopla em 1453 (coordenadas estilizadas, norte para cima)
PTS = {"cidade": (930, 660, "CONSTANTINOPLE"), "muralhas": (395, 560, "LAND WALLS"), "romano": (385, 735, "GATE OF ST. ROMANUS"),
       "blachernae": (470, 285, "BLACHERNAE"), "caligaria": (430, 345, "CALIGARIA"), "kerkoporta": (412, 425, "KERKOPORTA"),
       "hagiasophia": (1290, 610, "HAGIA SOPHIA"), "cornodeouro": (880, 318, "GOLDEN HORN"), "corrente": (1438, 418, "THE CHAIN"),
       "galata": (1270, 250, "GALATA"), "colunas": (1530, 175, "DOUBLE COLUMNS"), "campo": (250, 640, "OTTOMAN CAMP"),
       "asia": (1850, 700, "ASIAN SHORE")}
NAVIOS = {}
# terra ao sul do Corno de Ouro (a cidade e a Trácia a oeste das muralhas)
CIDADE = [(0, 262), (400, 262), (520, 300), (700, 355), (950, 392), (1200, 425), (1390, 468), (1452, 540), (1420, 650),
          (1300, 770), (1100, 860), (800, 905), (500, 935), (300, 958), (0, 975)]
# terra ao norte do Corno de Ouro (Gálata, Pera e a colina)
NORTE = [(0, 0), (1555, 0), (1560, 120), (1520, 260), (1482, 362), (1420, 392), (1250, 350), (1000, 296), (760, 250),
         (520, 205), (400, 222), (0, 222)]
ASIA = [(1700, 0), (1920, 0), (1920, 1080), (1650, 1080), (1610, 820), (1665, 600), (1640, 400), (1700, 200)]
MURO = [(432, 262), (420, 380), (405, 520), (392, 660), (380, 800), (366, 945)]
VISTA_MUNDO = ()


def _poly(pts, extra=""):
    return f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" {extra}/>'


def m_mapa(c, cid, s, e, idx, cor):
    acao = c["p"].get("acao", "pontos")
    dest = c["p"].get("destaca", "")
    land = 'fill="#c9ab78" stroke="#f3e6c4" stroke-width="5"'
    hat = f'fill="url(#{cid}-ht)"'
    svg = [f'<svg style="position:absolute;inset:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">',
           f'<defs><pattern id="{cid}-wv" width="60" height="30" patternUnits="userSpaceOnUse"><path d="M0 15 Q15 5 30 15 T60 15" fill="none" stroke="rgba(150,190,220,.18)" stroke-width="2"/></pattern>'
           f'<pattern id="{cid}-ht" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="14" stroke="rgba(90,60,30,.18)" stroke-width="3"/></pattern></defs>'
           f'<rect width="1920" height="1080" fill="#14304a"/><rect width="1920" height="1080" fill="url(#{cid}-wv)"/>']
    for P in (CIDADE, NORTE, ASIA):
        svg.append(_poly(P, land) + _poly(P, hat))
    # muralhas de terra (linha grossa com torres)
    muro = " ".join(f"{x},{y}" for x, y in MURO)
    svg.append(f'<polyline points="{muro}" fill="none" stroke="#5a3a1c" stroke-width="16" stroke-linejoin="round"/>'
               f'<polyline points="{muro}" fill="none" stroke="#e8dcc0" stroke-width="16" stroke-dasharray="10 26"/>')
    svg.append('<text x="150" y="860" font-family="League Gothic" font-size="64" letter-spacing="10" fill="rgba(60,40,20,.8)">THRACE</text>'
               '<text x="1730" y="430" font-family="League Gothic" font-size="64" letter-spacing="10" fill="rgba(60,40,20,.8)" transform="rotate(90 1730 430)">ASIA</text>'
               '<text x="560" y="1040" font-family="Playfair Display" font-style="italic" font-size="56" fill="rgba(220,235,245,.55)">Sea of Marmara</text>'
               '<text x="1588" y="560" font-family="Playfair Display" font-style="italic" font-size="44" fill="rgba(220,235,245,.5)" transform="rotate(-80 1588 560)">Bosphorus</text>')
    pts = dict(PTS)
    j = []
    for q, (k, (x, y, nome)) in enumerate(pts.items()):
        hi = k == dest
        r = 16 if hi else 10
        mark = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ORANGE if hi else "#2a1a0c"}" stroke="#fff" stroke-width="3"/>'
        tx = x + 24 if x < 1500 else x - 24
        anchor = "start" if x < 1500 else "end"
        if k == "campo":
            tx, anchor = x, "middle"
        ty = y - 18
        svg.append(f'<g id="{cid}-p-{k}">{mark}<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-family="League Gothic" font-size="{64 if hi else 42}" fill="{"#fff" if hi else "#2a1a0c"}" '
                   f'style="paint-order:stroke" stroke="{"#000" if hi else "rgba(255,255,255,.4)"}" stroke-width="{6 if hi else 2}">{E(nome)}</text></g>')
        j.append(f'tl.fromTo("#{cid}-p-{k}",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.25,ease:"back.out(2)"}},{0.15 + q * 0.06:.2f});')
    P = PTS
    rotulo = c["texto"].strip('"').replace("*", "") if c["texto"] not in ("fala", "—", "") else ""
    dur = min(2.2, max(0.8, e - s - 0.8))
    if acao.startswith("corrente"):
        # a corrente, elo a elo, da torre de Eugênio (cidade) à torre de Gálata
        x1, y1, x2, y2 = 1392, 470, 1482, 362
        svg.append(f'<line id="{cid}-ch" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{YELLOW}" stroke-width="12" stroke-dasharray="1" stroke-dashoffset="1" pathLength="1"/>'
                   f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="3" stroke-dasharray="6 10"/>'
                   f'<rect x="{x1 - 14}" y="{y1 - 14}" width="28" height="28" fill="#e8dcc0" stroke="#000" stroke-width="3"/>'
                   f'<rect x="{x2 - 14}" y="{y2 - 14}" width="28" height="28" fill="#e8dcc0" stroke="#000" stroke-width="3"/>')
        j.append(f'tl.fromTo("#{cid}-ch",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:{dur:.2f},ease:"power1.inOut"}},0.6);')
    if acao.startswith("distancia"):
        a, b = acao.split(":")[1].split("-")
        (x1, y1, _), (x2, y2, _) = P[a], P[b]
        svg.append(f'<line id="{cid}-d" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{YELLOW}" stroke-width="7" stroke-dasharray="1" stroke-dashoffset="1" pathLength="1"/>')
        j.append(f'tl.fromTo("#{cid}-d",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.8,ease:"power2.inOut"}},0.6);')
    if acao.startswith("rota"):
        alvo = acao.split(":")[1]
        if alvo == "colina":
            # navios por terra: da margem do Bósforo, colina acima atrás de Gálata, até o Corno de Ouro
            d = "M 1585 150 C 1450 60, 1150 90, 1080 200 S 980 300, 960 330"
        else:
            a, b = alvo.split(">")
            (x1, y1, _), (x2, y2, _) = P[a], P[b]
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 140
            d = f"M {x1} {y1} Q {cx:.0f} {cy:.0f} {x2} {y2}"
        svg.append(f'<path id="{cid}-rt" d="{d}" fill="none" stroke="{YELLOW}" stroke-width="8" stroke-dasharray="1" stroke-dashoffset="1" pathLength="1"/>')
        j.append(f'tl.fromTo("#{cid}-rt",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:{dur:.2f},ease:"power1.inOut"}},0.6);')
    if acao.startswith("ataque"):
        # setas do acampamento contra as muralhas de terra e dos navios contra o porto
        alvos = [((150, 380), (410, 420)), ((150, 560), (398, 600)), ((150, 740), (384, 740)), ((150, 900), (370, 900)),
                 ((900, 290), (900, 375)), ((1180, 340), (1190, 420))]
        for q, ((ax, ay), (bx, by)) in enumerate(alvos):
            svg.append(f'<line id="{cid}-a{q}" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{ORANGE}" stroke-width="10" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1" pathLength="1"/>'
                       f'<circle id="{cid}-h{q}" cx="{bx}" cy="{by}" r="16" fill="{ORANGE}" stroke="#000" stroke-width="3" opacity="0"/>')
            j += [f'tl.fromTo("#{cid}-a{q}",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.6,ease:"power2.in"}},{0.5 + q * 0.12:.2f});',
                  f'tl.fromTo("#{cid}-h{q}",{{opacity:0,scale:0.2,svgOrigin:"{bx} {by}"}},{{opacity:1,scale:1,svgOrigin:"{bx} {by}",duration:0.25}},{1.1 + q * 0.12:.2f});']
    svg.append("</svg>")
    fx, fy = P.get(dest, P["cidade"])[:2]
    body = f'<div id="{cid}-m" style="position:absolute;inset:0;transform-origin:{fx}px {fy}px">{"".join(svg)}</div>'
    j.insert(0, f'tl.fromTo("#{cid}-m",{{scale:1.0}},{{scale:1.16,duration:{e - s:.3f},ease:"power1.inOut"}},0);')
    if c["texto"] == "fala":
        t, jt = texto(c, cid + "w", idx, s, 900, 160, 1600, "wh", 64, 130)
    elif rotulo:
        t, jt, _ = literal(cid + "w", c["texto"], 880, 160, 1600, "wh", 84, 150, t0=1.2)
        if acao.startswith("distancia"):
            t = t.replace("z-index:6", f"z-index:6;color:{YELLOW}")
    else:
        t, jt = "", []
    return "#0f1a26", body + t, j + jt


def m_medidor(c, cid, s, e, idx, cor):
    """Água subindo até `ate` metros, com régua e a silhueta de 1,70 m para escala."""
    ate = float(c["p"].get("ate", "22"))
    topo = max(10.0, math.ceil(ate * 1.15 / 10) * 10)
    PX = 860 / topo
    H = int(ate * PX)
    pessoa = c["p"].get("pessoa") == "sim"
    passo = 10 if topo <= 50 else 20
    marks = "".join(f'<div style="position:absolute;left:0;bottom:{int(m * PX)}px;width:60px;height:4px;background:#fff"></div>'
                    f'<div style="position:absolute;left:74px;bottom:{int(m * PX) - 18}px;font-family:\'Archivo Black\';font-size:34px;color:#fff">{m} M</div>' for m in range(passo, int(topo) + 1, passo))
    body = (f'<div id="{cid}-f" style="position:absolute;left:0;right:0;bottom:0;height:{H}px;background:linear-gradient(180deg,#3c6f8f 0%,#1d4058 40%,#0b1c28 100%);'
            f'box-shadow:0 -10px 30px rgba(0,0,0,.6);z-index:3;transform-origin:50% 100%">'
            f'<div style="position:absolute;left:0;right:0;top:-14px;height:28px;background:repeating-radial-gradient(circle at 30px 30px,rgba(220,240,255,.85) 0 14px,transparent 15px 60px);background-size:60px 30px"></div></div>'
            f'<div style="position:absolute;left:1640px;bottom:0;width:200px;height:900px;z-index:5">{marks}</div>'
            f'<div id="{cid}-n" class="ln r3d" style="top:50px;left:0;width:1920px;font-size:190px;z-index:6">0 M</div>')
    if pessoa:
        h = max(40, int(1.7 * PX))
        body += (f'<svg style="position:absolute;left:820px;bottom:0;width:{int(h * 0.42)}px;height:{h}px;z-index:2" viewBox="0 0 42 100">'
                 f'<circle cx="21" cy="9" r="8" fill="#f3ead8"/><path d="M8 22 Q21 16 34 22 L36 58 L30 58 L28 100 L23 100 L21 64 L19 100 L14 100 L12 58 L6 58 Z" fill="#f3ead8"/></svg>'
                 f'<div class="ln cond" style="left:{820 + int(h * 0.42) + 16}px;bottom:{h - 10}px;top:auto;width:300px;text-align:left;font-size:36px;color:#f3ead8;z-index:2">← 1.70 M</div>')
    j = [f'const {cid}c={{v:0}};',
         f'tl.fromTo("#{cid}-f",{{scaleY:0}},{{scaleY:1,duration:{min(2.4, e - s - 0.3):.2f},ease:"power1.inOut"}},0.2);',
         f'tl.to({cid}c,{{v:{ate},duration:{min(2.4, e - s - 0.3):.2f},ease:"power1.inOut",onUpdate:()=>{{document.getElementById("{cid}-n").textContent=Math.round({cid}c.v)+" M"}}}},0.2);']
    t, jt = texto(c, cid + "w", idx, s, 260, 160, 1400, "wh", 64, 120)
    return COR["noite"], body + t, j + jt


def m_escurecer(c, cid, s, e, idx, cor):
    body = (f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" alt="">'
            f'<div id="{cid}-d" style="position:absolute;inset:0;background:#000;z-index:2"></div>')
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.0}},{{scale:1.06,duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-d",{{opacity:0}},{{opacity:0.82,duration:{max(0.5, e - s - 0.3):.2f},ease:"power1.in"}},0);']
    random.seed(c["n"] + VSEED)
    for q in range(16):
        x, sz, dl = random.randint(100, 1800), random.randint(4, 9), random.uniform(0, 1.5)
        body += f'<div id="{cid}-s{q}" style="position:absolute;left:{x}px;top:1100px;width:{sz}px;height:{sz}px;border-radius:50%;background:#ff8a2a;box-shadow:0 0 12px #ff6a00;z-index:3"></div>'
        j.append(f'tl.fromTo("#{cid}-s{q}",{{y:0,opacity:1}},{{y:-{random.randint(500, 1000)},opacity:0,duration:{random.uniform(1.6, 2.8):.2f},ease:"power1.out"}},{dl:.2f});')
    t, jt = texto(c, cid + "w", idx, s, 760, 260, 1400, "wh", 76, 220, entrada="acender")
    return COR["preto"], body + t, j + jt


def m_porta(c, cid, s, e, idx, cor):
    body = (f'<img id="{cid}-i" class="full" src="{img(c["p"]["img"])}" alt="">'
            f'<div id="{cid}-f" style="position:absolute;left:0;right:0;bottom:0;height:1080px;background:url(assets/img/T1.jpg) center/cover;filter:brightness(.7);z-index:3;transform-origin:50% 100%;'
            f'box-shadow:0 -14px 40px rgba(0,0,0,.7)"></div>')
    j = [f'tl.fromTo("#{cid}-i",{{scale:1.0}},{{scale:1.05,duration:{e - s:.3f},ease:"none"}},0);',
         f'tl.fromTo("#{cid}-f",{{scaleY:0}},{{scaleY:0.62,duration:{e - s:.3f},ease:"power1.in"}},0);']
    t, jt = texto(c, cid + "w", idx, s, 110, 160, 1600, "wh", 84, 260)
    return COR["preto"], body + t, j + jt


def m_escolha(c, cid, s, e, idx, cor):
    a, b, marca = c["p"]["a"], c["p"]["b"], c["p"].get("marca", "")
    half = (e - s) * 0.42
    fa = min(190, int(820 / (0.72 * max(4, len(a)))))
    fb = min(190, int(820 / (0.72 * max(4, len(b)))))
    body = (f'<div id="{cid}-a" style="position:absolute;left:0;top:0;width:960px;height:1080px;background:url(assets/img/{c["p"].get("img", "I05")}.jpg) center/cover"><div style="position:absolute;inset:0;background:rgba(10,16,26,.62)"></div></div>'
            f'<div id="{cid}-b" style="position:absolute;left:960px;top:0;width:960px;height:1080px;background:#050505"></div>'
            f'<div id="{cid}-at" class="ln c3d" style="top:{540 - fa // 2}px;left:40px;width:880px;font-size:{fa}px;z-index:3">{E(a)}</div>'
            f'<div id="{cid}-bt" class="ln" style="top:{540 - fb // 2}px;left:1000px;width:880px;font-size:{fb}px;color:{ORANGE};z-index:3">{E(b)}</div>'
            f'<div id="{cid}-vs" class="ln wh cond" style="top:500px;left:860px;width:200px;font-size:80px;z-index:4">OR</div>')
    j = [f'tl.fromTo("#{cid}-a",{{y:-1080}},{{y:0,duration:0.3,ease:"expo.out"}},0);',
         f'tl.fromTo("#{cid}-at",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.2}},0.15);',
         f'tl.fromTo("#{cid}-b",{{y:1080}},{{y:0,duration:0.3,ease:"expo.out"}},{half:.3f});',
         f'tl.fromTo("#{cid}-bt",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.2}},{half + 0.15:.3f});',
         f'tl.fromTo("#{cid}-vs",{{opacity:0}},{{opacity:1,duration:0.2}},{half + 0.3:.3f});']
    if marca in ("a", "b"):
        other = "a" if marca == "b" else "b"
        j += [f'tl.to("#{cid}-{other}t",{{opacity:0.25,duration:0.3}},{e - s - 0.9:.2f});',
              f'tl.to("#{cid}-{marca}t",{{scale:1.12,duration:0.3,ease:"back.out(2)"}},{e - s - 0.9:.2f});']
    return COR["preto"], body, j


def m_contador(c, cid, s, e, idx, cor):
    val = float(c["p"]["valor"])
    de = c["p"].get("de")
    pre, uni, sub = c["p"].get("pre", ""), c["p"].get("unidade", ""), c["p"].get("sub", "")
    if pre and pre[-1].isalpha():
        pre += " "
    dec = 1 if val != int(val) else 0
    nchar = len(pre) + len(f"{val:,.{dec}f}")
    fsn = min(280 if not de else 210, int(1800 / (0.74 * max(1, nchar))))
    body = (f'<div id="{cid}-n" class="ln r3d" style="top:{200 + (280 - fsn) // 2}px;left:0;width:1920px;font-size:{fsn}px;z-index:3">{E(pre)}0</div>'
            f'<div id="{cid}-u" class="ln ink" style="top:{560 if not de else 520}px;left:0;width:1920px;font-size:{min(110, int(1700 / (0.72 * max(6, len(uni)))))}px;z-index:3">{E(uni)}</div>'
            f'<div id="{cid}-s" class="ln cond" style="top:720px;left:0;width:1920px;font-size:56px;color:#6b1418;z-index:3">{E(sub)}</div>')
    d = max(0.6, min(1.4, e - s - 0.5))
    if de:
        dv = float(de)
        upd = f'document.getElementById("{cid}-n").textContent=Math.round({cid}c.a).toLocaleString("en-US")+"–"+Math.round({cid}c.b).toLocaleString("en-US")'
        j = [f'const {cid}c={{a:0,b:0}};', f'tl.to({cid}c,{{a:{dv},b:{val},duration:{d:.2f},ease:"power2.out",onUpdate:()=>{{{upd}}}}},0.1);']
    else:
        upd = f'document.getElementById("{cid}-n").textContent="{pre}"+{cid}c.v.toLocaleString("en-US",{{minimumFractionDigits:{dec},maximumFractionDigits:{dec}}})'
        j = [f'const {cid}c={{v:0}};', f'tl.to({cid}c,{{v:{val},duration:{d:.2f},ease:"power2.out",onUpdate:()=>{{{upd}}}}},0.1);']
    j += [f'tl.fromTo("#{cid}-u",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.25,ease:"expo.out"}},0.35);',
          f'tl.fromTo("#{cid}-s",{{opacity:0}},{{opacity:1,duration:0.4}},0.8);']
    marble = "linear-gradient(115deg,rgba(255,255,255,0) 40%,rgba(160,150,140,.25) 41%,rgba(255,255,255,0) 43%),linear-gradient(160deg,rgba(255,255,255,0) 60%,rgba(150,140,130,.2) 61%,rgba(255,255,255,0) 62%)," + COR["sweep"]
    return marble, body, j


def m_anel(c, cid, s, e, idx, cor):
    v = float(c["p"]["valor"])
    C = 2 * math.pi * 230
    body = (f'<svg style="position:absolute;left:220px;top:240px;width:600px;height:600px;overflow:visible" viewBox="-300 -300 600 600">'
            f'<circle r="230" fill="none" stroke="rgba(255,150,0,.18)" stroke-width="44"/>'
            f'<circle id="{cid}-arc" r="230" fill="none" stroke="{ORANGE}" stroke-width="44" stroke-linecap="round" transform="rotate(-90)" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}"/></svg>'
            f'<div id="{cid}-n" class="ln wh" style="top:455px;left:220px;width:600px;font-size:150px">0%</div>'
            f'<div id="{cid}-l" class="ln wh" style="top:380px;left:930px;width:860px;font-size:78px;text-align:left">{E(c["p"]["rotulo"])}</div>')
    j = [f'const {cid}c={{v:0}};',
         f'tl.fromTo("#{cid}-arc",{{attr:{{"stroke-dashoffset":{C:.1f}}}}},{{attr:{{"stroke-dashoffset":{C * (1 - v / 100):.1f}}},duration:1.2,ease:"power2.out"}},0.2);',
         f'tl.to({cid}c,{{v:{v},duration:1.2,ease:"power2.out",onUpdate:()=>{{document.getElementById("{cid}-n").textContent={cid}c.v.toFixed({1 if v != int(v) else 0})+"%"}}}},0.2);',
         f'tl.fromTo("#{cid}-l",{{opacity:0,x:60}},{{opacity:1,x:0,duration:0.35,ease:"expo.out"}},0.6);']
    return COR["preto"], body, j


def m_riscado(c, cid, s, e, idx, cor):
    pal, sub = c["p"]["palavra"], c["p"].get("sub", "")
    fs = min(300, int(1700 / (0.72 * max(3, len(pal)))))
    wbar = min(1700, int(len(pal) * fs * 0.72))
    body = (f'<div id="{cid}-wd" class="ln c3d" style="top:{400 - fs // 2}px;left:0;width:1920px;font-size:{fs}px">{E(pal)}</div>'
            f'<div id="{cid}-x" style="position:absolute;left:{960 - wbar // 2}px;top:{400 - 18}px;width:{wbar}px;height:36px;background:#0b0b0b;rotate:-6deg;transform-origin:0 50%;z-index:4;box-shadow:0 8px 20px rgba(0,0,0,.4)"></div>'
            f'<div id="{cid}-sub" class="ln" style="top:680px;left:0;width:1920px;font-size:{min(120, int(1700 / (0.72 * max(4, len(sub)))))}px;color:{YELLOW}">{E(sub)}</div>')
    j = [f'tl.fromTo("#{cid}-wd",{{opacity:0,scale:1.2}},{{opacity:1,scale:1,duration:0.2}},0.02);',
         f'tl.fromTo("#{cid}-x",{{scaleX:0}},{{scaleX:1,duration:0.25,ease:"power3.in"}},{min(0.6, (e - s) * 0.3):.2f});',
         f'tl.fromTo("#{cid}-sub",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.25,ease:"expo.out"}},{min(1.0, (e - s) * 0.5):.2f});']
    bg = {"brasa": COR["brasa"], "noite": COR["vinho"]}.get(cor, COR["vinho"] if cor in ("vinho", "noite") else COR["brasa"] if cor == "brasa" else COR["pedra"])
    return bg, body, j


def m_comparar(c, cid, s, e, idx, cor):
    a, b = c["p"]["a"], c["p"]["b"]
    NOMES = {"O2": ("LOUDON", "PASSENGER STEAMER"), "O11": ("BEROUW", "GUNBOAT"), "O1": ("CHARLES BAL", "BARQUE")}
    (na, sa), (nb, sb) = NOMES.get(a, (a, "")), NOMES.get(b, (b, ""))
    body = (f'<img id="{cid}-ca" class="obj" src="{objsrc(a)}" style="left:130px;top:300px;width:800px;z-index:3" alt="">'
            f'<img id="{cid}-cb" class="obj" src="{objsrc(b)}" style="left:990px;top:330px;width:800px;z-index:3" alt="">'
            f'<div id="{cid}-la" class="ln c3d" style="top:700px;left:150px;width:760px;font-size:110px">{E(na)}</div>'
            f'<div id="{cid}-lb" class="ln" style="top:700px;left:1010px;width:760px;font-size:110px;color:{ORANGE}">{E(nb)}</div>'
            f'<div id="{cid}-sa" class="ln cond" style="top:840px;left:150px;width:760px;font-size:48px;color:{CREAM}">{E(sa)}</div>'
            f'<div id="{cid}-sb" class="ln cond" style="top:840px;left:1010px;width:760px;font-size:48px;color:{CREAM}">{E(sb)}</div>'
            f'<div id="{cid}-vs" class="ln wh cond" style="top:390px;left:880px;width:160px;font-size:90px;z-index:5">VS</div>')
    j = [f'tl.fromTo("#{cid}-ca",{{x:-700,rotation:-8}},{{x:0,rotation:-2,duration:0.4,ease:"expo.out"}},0.05);',
         f'tl.fromTo("#{cid}-la",{{opacity:0}},{{opacity:1,duration:0.25}},0.35);', f'tl.fromTo("#{cid}-sa",{{opacity:0}},{{opacity:1,duration:0.25}},0.45);',
         f'tl.fromTo("#{cid}-cb",{{x:700,rotation:8}},{{x:0,rotation:2,duration:0.4,ease:"expo.out"}},{(e - s) * 0.4:.2f});',
         f'tl.fromTo("#{cid}-lb",{{opacity:0}},{{opacity:1,duration:0.25}},{(e - s) * 0.4 + 0.3:.2f});', f'tl.fromTo("#{cid}-sb",{{opacity:0}},{{opacity:1,duration:0.25}},{(e - s) * 0.4 + 0.4:.2f});',
         f'tl.fromTo("#{cid}-vs",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{(e - s) * 0.4 + 0.2:.2f});']
    return COR["vinho"], body, j


def m_citacao(c, cid, s, e, idx, cor):
    t, j, fs = literal(cid + "w", c["texto"], 260, 200, 1520, "wh serif", 96, 520, t0=0.2, gap=0.55, entrada="acender")
    body = t + f'<div id="{cid}-src" class="ln cond" style="top:880px;left:0;width:1920px;font-size:46px;color:{ORANGE}">{E(c["p"].get("fonte", ""))}</div>'
    j.append(f'tl.fromTo("#{cid}-src",{{opacity:0}},{{opacity:1,duration:0.4}},0.9);')
    return COR["noite"] if cor != "enxofre" else COR["vinho"], body, j


def m_pinheiro(c, cid, s, e, idx, cor):
    ib = next((i for i in idx if tok(w[i]["w"]).startswith("branch")), idx[len(idx) // 2] if idx else 0)
    tb = max(0.8, T(ib) - s)
    body = (f'<img src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-40px;top:-40px;width:2000px;height:1160px;object-fit:cover" alt="">'
            f'<svg style="position:absolute;inset:0;width:1920px;height:1080px" viewBox="0 0 1920 1080">'
            f'<path id="{cid}-t1" d="M 560 980 L 560 440" stroke="#2a1a0c" stroke-width="16" fill="none" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
            f'<path id="{cid}-c1" d="M 300 470 Q 330 380 400 390 Q 430 310 520 330 Q 560 270 620 320 Q 700 300 720 370 Q 800 380 820 470 Q 560 430 300 470 Z" stroke="#2a1a0c" stroke-width="8" fill="rgba(42,26,12,.25)" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
            f'<path id="{cid}-t2" d="M 1360 980 L 1360 430" stroke="#5a5550" stroke-width="44" fill="none" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
            f'<path id="{cid}-c2" d="M 1080 470 Q 1100 360 1190 360 Q 1220 250 1320 270 Q 1380 190 1460 260 Q 1560 250 1580 350 Q 1660 380 1640 470 Q 1360 420 1080 470 Z" stroke="#3a3530" stroke-width="8" fill="rgba(90,85,80,.55)" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
            f'</svg>'
            f'<div id="{cid}-l1" class="ln cond" style="top:700px;left:1440px;width:400px;font-size:64px;color:#6b1418;text-align:left">← TRUNK</div>'
            f'<div id="{cid}-l2" class="ln cond" style="top:250px;left:1640px;width:280px;font-size:64px;color:#6b1418;text-align:left">BRANCHES</div>'
            f'<div class="ln serif" style="top:1000px;left:0;width:1920px;font-size:40px;color:#2a1a0c">umbrella pine · eruption column</div>')
    j = [f'tl.fromTo("#{cid}-t1",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.6}},0.1);',
         f'tl.fromTo("#{cid}-t2",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.6}},0.2);',
         f'tl.fromTo("#{cid}-l1",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.3}},0.5);',
         f'tl.fromTo("#{cid}-c1",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.6}},{tb:.2f});',
         f'tl.fromTo("#{cid}-c2",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:0.7}},{tb + 0.1:.2f});',
         f'tl.fromTo("#{cid}-l2",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.3}},{tb + 0.3:.2f});']
    return COR["ocre"], body, j


def m_silencio(c, cid, s, e, idx, cor):
    linhas = [x.strip() for x in c["texto"].strip('"').split("/")] if c["texto"] not in ("—", "fala") else []
    body, j = "", []
    for q, L in enumerate(linhas):
        body += f'<div id="{cid}-l{q}" class="ln wh" style="top:{470 + q * 90 - 45 * (len(linhas) - 1)}px;left:0;width:1920px;font-size:62px;letter-spacing:0.06em">{E(L)}</div>'
        j.append(f'tl.fromTo("#{cid}-l{q}",{{opacity:0}},{{opacity:1,duration:0.9,ease:"power1.inOut"}},{0.3 + q * 0.9:.2f});')
    return COR["preto"], body, j


MOLDE = {"estudio": m_estudio, "etiqueta": m_etiqueta, "objeto": m_objeto, "preto": m_preto, "clipe": m_clipe, "respiro": m_respiro,
         "carta": m_carta, "inscricao": m_inscricao, "numerais": m_numerais, "selecao": m_selecao, "tarja": m_tarja, "colagem": m_colagem,
         "flutuantes": m_flutuantes, "busto-nuvem": m_busto_nuvem, "vista-cima": m_vista_cima, "acender": m_acender, "gigante": m_gigante,
         "mapa": m_mapa, "medidor": m_medidor, "escurecer": m_escurecer, "porta": m_porta, "escolha": m_escolha, "contador": m_contador,
         "anel": m_anel, "riscado": m_riscado, "comparar": m_comparar, "citacao": m_citacao, "pinheiro": m_pinheiro, "silencio": m_silencio}
CAM = {"respiro": "lento", "silencio": None, "escurecer": None, "mapa": None, "vista-cima": None, "etiqueta": None, "clipe": None, "tarja": None, "selecao": None}

# ---------------- montagem ----------------
os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "compositions")):
    os.remove(os.path.join(HERE, "compositions", f))
last = len(w) - 1
TOTAL = round(TE(last) + 2.5, 3)
usar = [c for c in cenas if T(c["i"]) - 0.08 < UNTIL]
if UNTIL < 1e8:
    TOTAL = round(min(TOTAL, UNTIL), 3)
bnds = [0.0] + [round(T(c["i"]) - 0.08, 3) for c in usar[1:]] + [TOTAL]
rel, cues = [], []
for k, c in enumerate(usar):
    s, e = bnds[k], bnds[k + 1]
    if e - s < 0.25:
        e = s + 0.25
    idx = list(range(c["i"], min(c["fim_i"], len(w))))
    cid = f"s{c['n']:03d}"
    cor = SECCOR[c["sec"]]
    bg, body, js = MOLDE[c["molde"]](c, cid, s, e, idx, cor)
    scene(cid, s, e, bg, body, js, trans=c["trans"], cam=CAM.get(c["molde"], "push"))
    if c["som"] != "—":
        cues.append((s + 0.03, c["som"]))
    rel.append(f"{c['n']:3d} | {s:7.2f}s | {e - s:4.1f}s | {c['molde']:<11} | {c['trans']:<9} | {c['som']:<7} | «{c['ancora']}» | "
               + (" ".join(w[i]["w"] for i in idx)[:70] if c["texto"] == "fala" else c["texto"][:70]))

# relógio no canto (capítulos 2 a 9): começa no fim da cena "numerais" de cada capítulo
HUD = []
cap = {}
for k, c in enumerate(usar):
    if c["sec"] in range(2, 11):  # EP03: capítulos T–18:00 (2) a T–00:00 (10)
        cap.setdefault(c["sec"], [k, k])[1] = k
for sec, (a, b) in sorted(cap.items()):
    st = bnds[a + 1] if usar[a]["molde"] == "numerais" and a + 1 < len(bnds) else bnds[a]
    en = bnds[b + 1]
    if en - st < 1:
        continue
    lab = HORAS.get(sec, "")
    if not lab:
        continue
    hid = f"hud{sec}"
    doc = (f'<template>\n  <style>#root{{position:absolute;inset:0}}</style>\n  <div id="root" data-composition-id="{hid}" data-width="{W_}" data-height="{H_}">\n'
           f'    <div id="{hid}-b" style="position:absolute;right:56px;top:46px;padding:8px 20px 6px 18px;background:rgba(0,0,0,.55);border:2px solid rgba(255,255,255,.25);border-radius:8px;'
           f'font-family:\'League Gothic\';font-size:48px;letter-spacing:0.04em;color:#fff;display:flex;align-items:center;gap:12px">'
           f'<span id="{hid}-d" style="width:14px;height:14px;border-radius:50%;background:{ORANGE};display:inline-block"></span>{lab}</div>\n  </div>\n'
           f'  <script>\n      const tl = gsap.timeline({{ paused: true }});\n      tl.fromTo("#{hid}-b",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.4}},0);\n'
           f'      tl.fromTo("#{hid}-d",{{opacity:1}},{{opacity:0.25,duration:0.5,repeat:{max(0, int((en - st) / 0.5) - 1)},yoyo:true,ease:"sine.inOut"}},0.4);\n'
           f'      window.__timelines["{hid}"] = tl;\n  </script>\n</template>\n')
    open(os.path.join(HERE, "compositions", f"{hid}.html"), "w", encoding="utf-8").write(doc)
    HUD.append((hid, round(st, 3), round(en - st, 3)))

SFX = {"whoosh": ("sfx_001.mp3", 2.90, 0.20, 5.5), "impacto": ("sfx_002.mp3", 1.85, 0.32, 2.6), "clique": ("sfx_003.mp3", 0.05, 0.38, 0.4),
       "pedras": ("sfx_005.mp3", 0.80, 0.38, 3.4)}
aud, lastw = [], -9
for n_, (t, kind) in enumerate(sorted(cues)):
    if kind == "whoosh" and t - lastw < 2.0:
        continue
    if kind == "whoosh":
        lastw = t
    f, peak, vol, flen = SFX[kind]
    st = round(t + 1 / 30 - peak, 3)
    off = 0.0
    if st < 0:
        off, st = -st, 0.0
    aud.append(f'<audio id="sx{n_:03d}" class="clip" src="assets/sfx/{f}" data-start="{st}" data-duration="{min(flen - off, TOTAL - st):.3f}" data-media-start="{off:.3f}" data-volume="{vol}" data-track-index="{20 + len(aud) % 4}"></audio>')

hosts = [f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;z-index:1"></div>' for cid, st, du in S]
hosts += [f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="2" data-track-kind="graphics" data-width="{W_}" data-height="{H_}" style="position:absolute;inset:0;z-index:5"></div>' for cid, st, du in HUD if st < TOTAL]
import wave as _wv
_wf = _wv.open(os.path.join(HERE, "assets", "audio", "voz-cortada.wav"))
VOZ = _wf.getnframes() / _wf.getframerate()
voice_dur = min(TOTAL - LEAD + SYNC, VOZ - 0.01)
# trilha: se for mais curta que o vídeo, entra de novo com 3 s de sobreposição (fade cruzado)
import subprocess as _sp
MUS = float(_sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(HERE, "assets", "audio", "musica-longa.mp3")],
                    capture_output=True, text=True).stdout.strip() or TOTAL)
MUSICA, t0, q = [], 0.0, 0
while t0 < TOTAL - 0.5:
    du = round(min(MUS, TOTAL - t0), 3)
    MUSICA.append(f'      <audio id="music{q or ""}" class="clip" src="assets/audio/musica-longa.mp3" data-start="{t0:.3f}" data-duration="{du}" data-media-start="0" data-volume="0.08" '
                  f'data-fade-in="{1.0 if q == 0 else 3.0}" data-fade-out="{2.0 if t0 + du >= TOTAL - 0.01 else 3.0}" data-track-index="{11 + q % 2}"></audio>')
    t0, q = t0 + MUS - 3.0, q + 1
MUSICA = "\n".join(MUSICA)
INDEX = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W_}, height={H_}" />
    <title>The Last 18 Hours of Constantinople</title>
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
      <audio id="voice" class="clip" src="assets/audio/voz-cortada.wav" data-start="{LEAD - SYNC:.3f}" data-duration="{min(voice_dur, TOTAL - LEAD + SYNC):.3f}" data-media-start="0" data-volume="1" data-track-index="10"></audio>
{MUSICA}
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
from collections import Counter
cnt = Counter(c["molde"] for c in usar)
with open(os.path.join(HERE, "tools", "relatorio-edicao.txt"), "w", encoding="utf-8") as f:
    f.write(f"Roteiro: {RE.ROTEIRO}\nCenas montadas: {len(usar)} de {len(cenas)} | duração {TOTAL}s\n")
    f.write("Moldes: " + ", ".join(f"{k} {v}" for k, v in cnt.most_common()) + "\n")
    f.write(f"Avisos de variedade: {len(avisos)}\n" + "".join(f"  - {a}\n" for a in avisos))
    f.write("\n  # | entra    | dur  | molde       | transição | som     | âncora | texto\n" + "\n".join(rel) + "\n")
print(f"duracao {TOTAL}s | cenas {len(usar)} | hud {len(HUD)} | sfx {len(aud)} | avisos {len(avisos)}")
