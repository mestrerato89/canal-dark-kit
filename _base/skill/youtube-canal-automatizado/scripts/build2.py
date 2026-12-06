"""Teste de 40 s v2: narração sem respirações + edição copiando o estilo da referência Costco
(https://es.pinterest.com/pin/1086986060083566595/).

Uso: python -I tools/tighten.py 64  (gera voz-cortada.wav e words-cut.json) e depois  python -I tools/build2.py
Gramática do Costco: fundo trocando a cada cena (estúdio cinza com vinheta, vermelho, preto, laranja, quadriculado verde-água,
grafite); letras com volume 3D; objeto no centro com o texto ATRÁS dele; palavras entrando com desfoque; faixas diagonais;
grade de letras com a palavra destacada; gráfico que se desenha; etiqueta amarela digitando; anel de porcentagem;
tela preta com texto pequeno e palavra-chave laranja. Câmera sempre empurrando.
"""
import json, os, html, random

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
w = json.load(open(os.path.join(HERE, "tools", "words-cut.json"), encoding="utf-8"))
LEAD = 0.25
T = lambda i: round(w[i]["s"] + LEAD, 3)
TE = lambda i: round(w[i]["e"] + LEAD, 3)
E = html.escape
LAST = 125                                   # "new." de "Tremors were nothing new."
TOTAL = round(TE(LAST) + 1.2, 3)
ORANGE, RED, CREAM, YELLOW = "#ff6a00", "#e0301e", "#f3ead8", "#f6d84a"
BG = {
    "sweep": "radial-gradient(ellipse at 50% 38%,#f6f6f3 0%,#dcdcd8 55%,#9d9d99 100%)",
    "red": "radial-gradient(ellipse at 50% 40%,#e8463a 0%,#c42a20 60%,#7d140f 100%)",
    "black": "#050505",
    "orange": "radial-gradient(ellipse at 50% 40%,#f6852c 0%,#d9531a 55%,#8a2a08 100%)",
    "char": "radial-gradient(ellipse at 50% 45%,#3a3a3a 0%,#232323 60%,#121212 100%)",
    "teal": "repeating-linear-gradient(0deg,rgba(255,255,255,.12) 0 2px,transparent 2px 60px),repeating-linear-gradient(90deg,rgba(255,255,255,.12) 0 2px,transparent 2px 60px),#2f9e95",
    "lightgrid": "repeating-linear-gradient(0deg,rgba(0,0,0,.06) 0 2px,transparent 2px 48px),repeating-linear-gradient(90deg,rgba(0,0,0,.06) 0 2px,transparent 2px 48px),radial-gradient(ellipse at 50% 40%,#fafaf8,#d5d5d1)",
}
EXTRUDE_CREAM = "0 2px 0 #cdbf a6,0 4px 0 #b4a488,0 6px 0 #9b8a6d,0 8px 0 #7e6e54,0 16px 26px rgba(0,0,0,.55)".replace("cdbf a6", "cdbfa6")
EXTRUDE_RED = "0 2px 0 #b8261a,0 4px 0 #9c1f15,0 6px 0 #801910,0 8px 0 #63120b,0 16px 26px rgba(0,0,0,.45)"

CSS = f"""#root{{position:absolute;inset:0;overflow:hidden}}
.cam{{position:absolute;inset:0;transform-origin:50% 45%}}
.ln{{position:absolute;left:40px;width:1000px;text-align:center;font-family:'Archivo Black';text-transform:uppercase;letter-spacing:-0.02em;line-height:0.92}}
.wd{{display:inline-block;margin:0 14px 0 0}}
.c3d{{color:{CREAM};text-shadow:{EXTRUDE_CREAM}}}
.r3d{{color:{RED};text-shadow:{EXTRUDE_RED}}}
.sm{{color:#fff;font-size:76px;text-shadow:0 4px 18px rgba(0,0,0,.6)}}
.key{{color:{ORANGE}}}
.obj{{position:absolute;filter:drop-shadow(0 34px 34px rgba(0,0,0,.5))}}
.card{{position:absolute;border:14px solid #fff;box-shadow:0 30px 60px rgba(0,0,0,.5);overflow:hidden}}
.card img{{width:100%;height:100%;object-fit:cover}}
.vig{{position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,0) 60%,rgba(0,0,0,.35) 100%);pointer-events:none}}"""

os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "compositions")):
    os.remove(os.path.join(HERE, "compositions", f))
S = []

def words(sid, idx, top, cls="c3d", size=130, key=(), keycls="key", t0=0.0, stack=False, z=3, left=40, width=1000):
    """Palavras entrando com desfoque na hora em que são faladas (como no Costco)."""
    spans, js = [], []
    for i in idx:
        k = i in key
        txt = E(w[i]["w"].upper())
        disp = "display:block;" if stack else ""
        spans.append(f'<span id="{sid}-{i}" class="wd {keycls if k else ""}" style="{disp}">{txt}</span>')
        js.append(f'tl.fromTo("#{sid}-{i}",{{opacity:0,filter:"blur(14px)",scale:1.15}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.18,ease:"power3.out"}},{max(0, T(i) - t0 - 0.03):.3f});')
    box = f'<div id="{sid}" class="ln {cls}" style="top:{top}px;font-size:{size}px;z-index:{z};left:{left}px;width:{width}px" data-layout-allow-overflow data-layout-allow-overlap>{" ".join(spans)}</div>'
    return box, js

def obj(id_, src, style, t, frm="y:520,scale:0.7", float_=True, dur=0.0):
    """Objeto entra com desfoque de movimento e depois flutua de leve."""
    js = [f'tl.fromTo("#{id_}",{{{frm},opacity:0,filter:"blur(16px) drop-shadow(0 34px 34px rgba(0,0,0,.5))"}},{{y:0,x:0,scale:1,rotation:0,opacity:1,filter:"blur(0px) drop-shadow(0 34px 34px rgba(0,0,0,.5))",duration:0.4,ease:"expo.out"}},{t:.3f});']
    if float_ and dur > t + 0.5:
        js.append(f'tl.to("#{id_}",{{y:-24,rotation:3,duration:{dur - t - 0.4:.3f},ease:"sine.inOut"}},{t + 0.4:.3f});')
    return f'<img id="{id_}" class="obj" src="assets/{src}" style="{style}" alt="">', js

def scene(cid, start, end, bg, body, js):
    dur = round(end - start, 3)
    cam = [f'tl.fromTo("#{cid}-cam",{{scale:1.12,filter:"blur(10px)"}},{{scale:1,filter:"blur(0px)",duration:0.2,ease:"power3.out"}},0);',
           f'tl.to("#{cid}-cam",{{scale:1.06,duration:{max(0.1, dur - 0.2):.3f},ease:"none"}},0.2);']
    doc = (f'<template>\n  <style>\n{CSS}\n#root{{background:{bg}}}\n  </style>\n'
           f'  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">\n    <div id="{cid}-cam" class="cam">\n{body}\n    </div>\n    <div class="vig"></div>\n  </div>\n'
           f'  <script>\n      const tl = gsap.timeline({{ paused: true }});\n      ' + "\n      ".join(cam + js) +
           f'\n      window.__timelines["{cid}"] = tl;\n  </script>\n</template>\n')
    open(os.path.join(HERE, "compositions", f"{cid}.html"), "w", encoding="utf-8").write(doc)
    S.append((cid, start, dur))

b = lambda i: round(T(i) - 0.08, 3)
CUTS = [0, 2, 10, 20, 23, 26, 32, 37, 45, 49, 53, 59, 60, 62, 63, 67, 77, 89, 96, 103, 114, 122]
bounds = [0.0] + [b(i) for i in CUTS[1:]] + [TOTAL]
R = {CUTS[k]: (bounds[k], bounds[k + 1]) for k in range(len(CUTS))}

# 1 — abertura do Costco: estúdio cinza, foto P&B embaixo, título vermelho 3D em cima
s, e = R[0]
t, j = words("a", [0, 1], 250, "r3d", 260, t0=s, stack=True)
body = f'<img id="a-i" src="assets/img/cena-01-pb.jpg" style="position:absolute;left:-560px;top:900px;width:2200px" alt="">\n' + t
j += ['tl.fromTo("#a-i",{y:200,opacity:0},{y:0,opacity:1,duration:0.5,ease:"expo.out"},0);']
scene("c01", s, e, BG["sweep"], body, j)

# 2 — THE PEOPLE OF POMPEII HAD: busto entra por baixo e tampa parte das letras (a mão com a bandeja)
s, e = R[2]
t1, j1 = words("b", [2, 3, 4], 250, "sm", 54, t0=s)
t2, j2 = words("b2", [5, 6, 7, 8, 9], 420, "r3d", 190, key=(8,), keycls="", t0=s)
o, jo = obj("b-o", "el/busto-cesar.png", "left:120px;top:900px;width:840px;z-index:5", T(8) - s, dur=e - s)
scene("c02", s, e, BG["sweep"], t1.replace('class="ln sm"', 'class="ln sm" ') + "\n" + t2 + "\n" + o, j1 + j2 + jo)

# 3 — grade de letras com NOTHING destacado (GENEROSITY)
s, e = R[10]
t1, j1 = words("c", list(range(10, 16)), 150, "c3d", 96, t0=s)
random.seed(7)
ABC = "OFEC"
rows, word_row = 11, 6
cells = []
for r in range(rows):
    line = "NOTHING" if r == word_row else "".join(random.choice(ABC) for _ in range(7))
    for c, ch in enumerate(line):
        hl = r == word_row
        cells.append(f'<div class="gc{" gh" if hl else ""}" id="c-g{r}-{c}" style="left:{130 + c * 118}px;top:{560 + r * 112}px">{ch}</div>')
grid = (f'<style>.gc{{position:absolute;width:104px;height:98px;border:3px solid rgba(255,255,255,.55);color:rgba(255,255,255,.75);font-family:\'Archivo Black\';font-size:56px;display:flex;align-items:center;justify-content:center}}</style>'
        f'<div id="c-bar" style="position:absolute;left:122px;top:{552 + word_row * 112}px;width:834px;height:114px;background:rgba(255,255,255,.9);transform-origin:0 50%"></div>' + "".join(cells))
j = j1 + ['tl.fromTo("#c-bar",{scaleX:0},{scaleX:1,duration:0.35,ease:"power3.inOut"},%.3f);' % (T(16) - s - 0.05)]
j += [f'tl.fromTo("#c-g{word_row}-{c}",{{color:"rgba(255,255,255,.75)"}},{{color:"#c42a20",duration:0.05}},{T(16) - s + 0.04 * c:.3f});' for c in range(7)]
t2, j2 = words("c2", [17, 18, 19], 1840 - 560, "c3d", 96, t0=s)
scene("c03", s, e, BG["red"], t1 + "\n" + grid + "\n" + t2, j + j2)

# 4 — tela preta, texto pequeno, palavra laranja (IT'S SCIENCE) + pedrinhas caindo
s, e = R[20]
t, j = words("d", [20, 21, 22], 880, "sm", 92, key=(22,), t0=s)
random.seed(3)
stones = []
for k in range(26):
    x, sz, dl = random.randint(40, 1040), random.randint(10, 30), random.uniform(0, 1.2)
    stones.append(f'<div id="d-s{k}" style="position:absolute;left:{x}px;top:-60px;width:{sz}px;height:{sz}px;border-radius:40%;background:#8d877c"></div>')
    j.append(f'tl.fromTo("#d-s{k}",{{y:0}},{{y:2050,duration:{random.uniform(0.7, 1.2):.2f},ease:"power2.in"}},{dl:.2f});')
scene("c04", s, e, BG["black"], "".join(stones) + "\n" + t, j)

# 5 — o teto: foto P&B como objeto na frente do texto 3D vermelho
s, e = R[23]
t, j = words("e", [23, 24, 25], 300, "r3d", 160, t0=s, stack=True, z=2)
body = t + '\n<div id="e-c" class="card" style="left:150px;top:820px;width:780px;height:760px;z-index:4"><img src="assets/img/cena-11-pb.jpg" alt=""></div>'
j += ['tl.fromTo("#e-c",{y:700,rotation:-14,filter:"blur(14px)"},{y:0,rotation:-4,filter:"blur(0px)",duration:0.4,ease:"expo.out"},0.15);',
      'tl.to("#e-c",{rotation:-2,x:8,duration:0.05,repeat:%d,yoyo:true,ease:"none"},0.7);' % int((e - s - 0.8) / 0.05)]
scene("c05", s, e, BG["sweep"], body, j)

# 6 — fundo laranja (AND SUDDENLY), ânforas sobem como o carrinho
s, e = R[26]
t, j = words("f", list(range(26, 32)), 300, "c3d", 110, key=(31,), keycls="", t0=s)
t = t.replace('id="f-31" class="wd "', f'id="f-31" class="wd " style="color:{YELLOW};font-size:170px;display:block"')
o, jo = obj("f-o", "el/anforas.png", "left:140px;top:860px;width:800px;z-index:4", 0.25, dur=e - s)
scene("c06", s, e, BG["orange"], t + "\n" + o, j + jo)

# 7 — preto: SO HERE IS THE QUESTION
s, e = R[32]
t, j = words("g", list(range(32, 37)), 860, "sm", 84, key=(36,), t0=s)
scene("c07", s, e, BG["black"], t, j)

# 8 — faixas diagonais varrendo a tela (PSYCHOLOGY / NOTHING TO DO / FOOD)
s, e = R[37]
rib = [("HISTORIANS", "#d94a6b", 38, -28, 520), ("ARGUED", "#b6c430", 40, 22, 900), ("2000 YEARS", ORANGE, 43, -18, 1300)]
body, j = [], []
for k, (txt, col, wi, rot, y) in enumerate(rib):
    rid = f"h-r{k}"
    body.append(f'<div id="{rid}" style="position:absolute;left:-200px;top:{y}px;width:1500px;height:200px;border-radius:100px;background:{col};rotate:{rot}deg;'
                f'display:flex;align-items:center;justify-content:center;font-family:\'Archivo Black\';font-size:120px;color:#fff;text-shadow:0 6px 0 rgba(0,0,0,.18);box-shadow:0 20px 40px rgba(0,0,0,.45)">{txt}</div>')
    j.append(f'tl.fromTo("#{rid}",{{x:{-1700 if k % 2 == 0 else 1700},filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},{max(0, T(wi) - s - 0.1):.3f});')
scene("c08", s, e, BG["char"], "\n".join(body), j)

# 9 — caderno sobre quadriculado verde-água, texto adesivo (SOMEONE GIVES YOU SOMETHING FOR FREE)
s, e = R[45]
note = ('<div id="i-nb" style="position:absolute;left:110px;top:420px;width:860px;height:1080px;background:repeating-linear-gradient(0deg,#cfd8e3 0 2px,#fff 2px 54px);'
        'border-radius:14px;box-shadow:0 30px 60px rgba(0,0,0,.4);border-left:40px solid #e9e9e9"></div>'
        '<div id="i-pen" style="position:absolute;left:150px;top:560px;width:22px;height:700px;background:linear-gradient(90deg,#8cb6b2,#5d8f8a);border-radius:6px;rotate:4deg"></div>')
spans, j = [], []
for i in (45, 46, 47, 48):
    spans.append(f'<span id="i-{i}" style="display:block;font-family:\'Archivo Black\';font-size:{170 if i == 48 else 120}px;color:#fff;line-height:0.95;'
                 f'-webkit-text-stroke:10px #1e6f69;paint-order:stroke fill;text-shadow:10px 10px 0 #1e6f69">{E(w[i]["w"].upper())}</span>')
    j.append(f'tl.fromTo("#i-{i}",{{opacity:0,scale:1.4,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.2,ease:"back.out(2)"}},{max(0, T(i) - s - 0.03):.3f});')
body = note + f'<div id="i-t" style="position:absolute;left:190px;top:620px;width:760px;text-align:center;rotate:-4deg;z-index:3">{"".join(spans)}</div>'
j = ['tl.fromTo("#i-nb",{rotation:-12,y:200},{rotation:-3,y:0,duration:0.4,ease:"expo.out"},0);'] + j
scene("c09", s, e, BG["teal"], body, j)

# 10 — preto + anel de progresso em volta do relógio (17%)
s, e = R[49]
t, j = words("k", [49, 50, 51, 52], 380, "sm", 84, key=(52,), t0=s)
C = 2 * 3.14159 * 250
ring = (f'<svg style="position:absolute;left:240px;top:700px;width:600px;height:600px;overflow:visible" viewBox="-300 -300 600 600">'
        f'<circle r="250" fill="none" stroke="rgba(255,150,0,.18)" stroke-width="40"/>'
        f'<circle id="k-arc" r="250" fill="none" stroke="{ORANGE}" stroke-width="40" stroke-linecap="round" transform="rotate(-90)" stroke-dasharray="{C:.1f}" stroke-dashoffset="{C:.1f}"/></svg>'
        f'<div id="k-n" class="ln" style="top:900px;font-size:150px;color:#fff;font-family:\'League Gothic\'">18:00</div>')
j += [f'tl.fromTo("#k-arc",{{attr:{{"stroke-dashoffset":{C:.1f}}}}},{{attr:{{"stroke-dashoffset":{C * 0.25:.1f}}},duration:{e - s - 0.6:.3f},ease:"power2.out"}},0.4);',
      'tl.fromTo("#k-n",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:0.25,ease:"expo.out"},0.4);']
scene("c10", s, e, BG["black"], t + "\n" + ring, j)

# 11 — foto colorida com etiqueta amarela digitando (COSTCO'S FREE SAMPLE PROGRAM)
s, e = R[53]
label = " ".join(w[i]["w"].upper().strip(".") for i in range(53, 59))
n = len(label)
body = ('<img id="l-i" src="assets/img/cena-02.jpg" style="position:absolute;left:-1150px;top:0;height:1920px;width:3440px;max-width:none" alt="">'
        f'<div id="l-chip" style="position:absolute;left:110px;top:1180px;width:860px;padding:26px 30px;background:{YELLOW};box-shadow:0 18px 40px rgba(0,0,0,.45);'
        f'font-family:\'Archivo Black\';font-size:62px;line-height:1.05;color:#111;transform-origin:0 50%"><span id="l-txt" style="display:inline-block">{E(label)}</span></div>')
j = [f'tl.fromTo("#l-i",{{scale:1.0}},{{scale:1.18,duration:{e - s:.3f},ease:"none"}},0);',
     'tl.fromTo("#l-chip",{scaleX:0},{scaleX:1,duration:0.25,ease:"expo.out"},0.1);',
     f'tl.fromTo("#l-txt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{max(0.4, TE(58) - T(53)):.3f},ease:"steps({n})"}},{T(53) - s:.3f});']
scene("c11", s, e, BG["black"], body, j)

# 12-14 — lista: objeto no centro, palavra 3D ATRÁS dele (FORTY SIX BILLION DOLLARS / FREE SAMPLES)
for cut, i, lab, src, style in ((59, 59, "BAKERIES", "card", ""), (60, 60, "WINE BARS", "el/anforas.png", "left:200px;top:640px;width:680px;z-index:4"),
                                (62, 62, "BATHHOUSES", "el/vaso.png", "left:290px;top:560px;width:500px;z-index:4")):
    s, e = R[cut]
    fs = min(250, int(1000 / (0.74 * len(lab))))
    cid = f"m{i}"
    body = f'<div id="{cid}-t" class="ln r3d" style="top:{760 - fs // 2}px;font-size:{fs}px;z-index:2">{lab}</div>\n'
    j = [f'tl.fromTo("#{cid}-t",{{opacity:0,filter:"blur(14px)",scale:1.2}},{{opacity:1,filter:"blur(0px)",scale:1,duration:0.2}},0.02);']
    if src == "card":
        body += f'<div id="{cid}-o" class="card" style="left:230px;top:600px;width:620px;height:520px;z-index:4"><img src="assets/img/cena-02.jpg" style="object-position:8% 50%" alt=""></div>'
        j.append(f'tl.fromTo("#{cid}-o",{{y:700,rotation:12,filter:"blur(14px)"}},{{y:0,rotation:-5,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},0.12);')
    else:
        o, jo = obj(f"{cid}-o", src, style, 0.12, dur=e - s)
        body += o
        j += jo
    scene(f"c{i}", s, e, BG["sweep"], body, j)

# 15 — muros com grafite: mancha vermelha atrás, papel rasgado, texto torto
s, e = R[63]
o1, j1 = obj("n-ink", "el/tinta-vermelha.png", "left:40px;top:500px;width:1000px;z-index:1", 0.0, frm="scale:0.2", float_=False)
body = ('<img id="n-bg" src="assets/el/fundo-papel-antigo.png" style="position:absolute;left:-40px;top:-40px;width:1160px;height:2000px;object-fit:cover" alt="">\n' + o1 +
        '\n<img id="n-p" src="assets/el/papel-rasgado.png" style="position:absolute;left:100px;top:640px;width:880px;height:640px;object-fit:fill;z-index:2;rotate:-4deg" alt="">')
t, j = words("n", [63, 64, 65, 66], 760, "", 110, key=(66,), keycls="", t0=s, z=3, left=150, width=780)
t = t.replace('class="ln "', 'class="ln" ').replace(f'id="n-66" class="wd "', f'id="n-66" class="wd " style="color:{RED};font-size:150px;display:block"')
t = t.replace('style="top:760px;', 'style="color:#111;rotate:-4deg;top:760px;')
scene("c15", s, e, BG["sweep"], body + "\n" + t, j1 + j)

# 16 — vulcão no centro, GREEN MOUNTAIN 3D atrás (texto atrás do objeto)
s, e = R[67]
t1, j1 = words("p", list(range(67, 72)), 180, "", 70, t0=s)
t1 = t1.replace('class="ln "', 'class="ln" ').replace('style="top:180px;', 'style="color:#333;top:180px;')
t2, j2 = words("p2", [72, 73], 470, "c3d", 230, t0=s, stack=True, z=2)
t2 = t2.replace('class="ln c3d"', 'class="ln c3d" ').replace('id="p2-72" class="wd "', 'id="p2-72" class="wd " style="display:block;color:#8ccf5a"')
o, jo = obj("p-v", "el/vulcao.png", "left:-20px;top:900px;width:1120px;z-index:4", T(73) - s, dur=e - s)
t3, j3 = words("p3", [74, 75, 76], 1700, "", 70, t0=s, z=5)
t3 = t3.replace('class="ln "', 'class="ln" ').replace('style="top:1700px;', 'style="color:#fff;text-shadow:0 4px 16px #000;top:1700px;')
scene("c16", s, e, BG["sweep"], t1 + "\n" + t2 + "\n" + o + "\n" + t3, j1 + j2 + jo + j3)

# 17 — quadriculado claro, texto pequeno (THE MOST POWERFUL WORD IN MARKETING), VOLCANO em laranja
s, e = R[77]
t, j = words("q", list(range(77, 89)), 760, "", 84, key=(88,), t0=s)
t = t.replace('class="ln "', 'class="ln" ').replace('style="top:760px;', 'style="color:#151515;top:760px;')
scene("c17", s, e, BG["lightgrid"], t, j)

# 18 — preto: TO THEM, THIS WAS JUST A MOUNTAIN.
s, e = R[89]
t, j = words("r", list(range(89, 96)), 820, "sm", 90, key=(95,), t0=s)
scene("c18", s, e, BG["black"], t, j)

# 19 — vermelho: busto com WARNED 3D atrás
s, e = R[96]
t1, j1 = words("s", [96, 97, 98], 260, "c3d", 110, t0=s)
t2, j2 = words("s2", [99, 100, 101, 102], 470, "c3d", 200, t0=s, stack=False, z=2)
o, jo = obj("s-o", "el/busto-david.png", "left:150px;top:820px;width:780px;z-index:4", 0.25, dur=e - s)
scene("c19", s, e, BG["red"], t1 + "\n" + t2 + "\n" + o, j1 + j2 + jo)

# 20 — AD 62 + sismógrafo laranja se desenhando (gráfico do TWO THOUSAND PERCENT)
s, e = R[103]
t1, j1 = words("u", list(range(103, 113)), 200, "", 72, t0=s)
t1 = t1.replace('class="ln "', 'class="ln" ').replace('style="top:200px;', 'style="color:#222;top:200px;')
seis = ("M 0 300 L 60 300 L 90 260 L 120 340 L 150 300 L 200 300 L 230 120 L 260 470 L 290 60 L 320 520 L 350 180 L 380 400 "
        "L 410 250 L 440 330 L 480 300 L 560 300 L 590 230 L 620 360 L 650 300 L 760 300 L 790 270 L 820 320 L 900 300")
body = (t1 + f'\n<div id="u-n" class="ln r3d" style="top:620px;font-size:300px;z-index:2">AD 62</div>'
        f'\n<svg style="position:absolute;left:90px;top:960px;width:900px;height:600px;overflow:visible;z-index:3" viewBox="0 0 900 600">'
        f'<path id="u-p" d="{seis}" fill="none" stroke="{ORANGE}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
j = j1 + [f'tl.fromTo("#u-n",{{opacity:0,scale:1.5,filter:"blur(16px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"expo.out"}},{T(113) - s - 0.05:.3f});',
          f'tl.fromTo("#u-p",{{attr:{{"stroke-dashoffset":1}}}},{{attr:{{"stroke-dashoffset":0}},duration:1.0,ease:"power1.inOut"}},{T(104) - s:.3f});']
scene("c20", s, e, BG["sweep"], body, j)

# 21 — foto da destruição com etiqueta amarela digitando
s, e = R[114]
label = " ".join(w[i]["w"].upper().strip(".,") for i in range(114, 122))
n = len(label)
body = ('<img id="v-i" src="assets/img/cena-10.jpg" style="position:absolute;left:-1150px;top:0;height:1920px;width:3440px;max-width:none" alt="">'
        f'<div id="v-chip" style="position:absolute;left:110px;top:1240px;width:860px;padding:26px 30px;background:{YELLOW};box-shadow:0 18px 40px rgba(0,0,0,.45);'
        f'font-family:\'Archivo Black\';font-size:58px;line-height:1.05;color:#111;transform-origin:0 50%"><span id="v-txt" style="display:inline-block">{E(label)}</span></div>')
j = [f'tl.fromTo("#v-i",{{x:0}},{{x:-260,duration:{e - s:.3f},ease:"none"}},0);',
     'tl.fromTo("#v-chip",{scaleX:0},{scaleX:1,duration:0.25,ease:"expo.out"},0.05);',
     f'tl.fromTo("#v-txt",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{max(0.4, TE(121) - T(114)):.3f},ease:"steps({n})"}},{T(114) - s:.3f});']
scene("c21", s, e, BG["black"], body, j)

# 22 — preto, TREMORS WERE NOTHING NEW. com a tela tremendo
s, e = R[122]
t, j = words("x", [122, 123, 124, 125], 860, "sm", 96, key=(124, 125), t0=s)
j.append(f'tl.fromTo("#x",{{x:-10}},{{x:10,duration:0.05,repeat:12,yoyo:true,ease:"none"}},{T(122) - s:.3f});')
scene("c22", s, e, BG["black"], t, j)

# ---------- som ----------
SFX = {"whoosh": ("sfx_001.mp3", 2.90, 0.26, 5.5), "impact": ("sfx_002.mp3", 1.85, 0.40, 2.6), "click": ("sfx_003.mp3", 0.05, 0.5, 0.4),
       "stone": ("sfx_005.mp3", 0.80, 0.5, 3.4)}
cues = [(T(0), "impact"), (T(8), "whoosh"), (T(16), "click"), (T(20), "stone"), (T(31), "whoosh"), (T(38), "whoosh"), (T(40), "click"), (T(43), "impact"),
        (T(48), "click"), (T(52), "click"), (T(53), "click"), (T(60), "whoosh"), (T(62), "whoosh"), (T(66), "click"), (T(73), "impact"),
        (T(88), "click"), (T(99), "whoosh"), (T(113), "impact"), (T(124), "impact")]
aud = []
for n_, (t, kind) in enumerate(sorted(cues)):
    f, peak, vol, flen = SFX[kind]
    st = round(t + 1 / 30 - peak, 3)
    off = 0.0
    if st < 0:
        off, st = -st, 0.0
    aud.append(f'<audio id="sx{n_:02d}" class="clip" src="assets/sfx/{f}" data-start="{st}" data-duration="{min(flen - off, TOTAL - st):.3f}" data-media-start="{off:.3f}" data-volume="{vol}" data-track-index="{20 + n_ % 4}"></audio>')

hosts = [f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:1"></div>' for cid, st, du in S]
INDEX = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Pompeii reel test v2</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      {chr(10).join("      " + h for h in hosts)}
      <audio id="voice" class="clip" src="assets/audio/voz-cortada.wav" data-start="{LEAD}" data-duration="{TOTAL - LEAD:.3f}" data-media-start="0" data-volume="1" data-track-index="10"></audio>
      <audio id="music" class="clip" src="assets/audio/musica.mp3" data-start="0" data-duration="{TOTAL}" data-media-start="44" data-volume="0.09" data-fade-in="0.4" data-fade-out="1.2" data-track-index="11"></audio>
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
print(f"duracao {TOTAL}s | cenas {len(S)} | media {TOTAL / len(S):.2f}s | " + " ".join(f"{c}:{d:.1f}" for c, _, d in S))
