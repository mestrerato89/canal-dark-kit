"""Teste de 40 s, vertical 1080x1920, no estilo das 3 referências (Costco / Stripe / cérebro).

Uso: python -I tools/build.py   (gera index.html + compositions/ a partir de words.json da narração)
Regras de estilo (medidas nas referências): corte a cada 1-3 s, texto palavra por palavra na fala, palavra-chave
gigante em cor, objetos recortados interagindo com o texto, cartões de foto inclinados em 3D sobre papel ou
quadriculado, câmera sempre em movimento, transições de tinta, glitch, flash e chicote.
"""
import json, os, html

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = os.path.join(os.environ.get("EPISODIO", "."), "audio", "words.json")
w = json.load(open(WORDS, encoding="utf-8"))
LEAD = 0.3
T = lambda i: round(w[i]["s"] + LEAD, 3)        # início da palavra i no vídeo
TE = lambda i: round(w[i]["e"] + LEAD, 3)
E = html.escape
RED, AMBER, INK, PAPER, BLACK = "#d7261e", "#ffb000", "#f5efe4", "#e9dfcc", "#0b0a09"
TOTAL = round(TE(76) + 1.4, 3)

# ---------- peças ----------
def words_block(sid, idx, top, size=78, key=(), keysize=210, color=INK, keycolor=RED, t0=0.0, align="center", font="Archivo Black", width=940, left=70, stack=False):
    """Texto que entra palavra por palavra na hora em que é falada. key = índices em destaque."""
    spans, js = [], []
    for i in idx:
        k = i in key
        txt = E(w[i]["w"].upper())
        sid_w = f"{sid}-w{i}"
        # a palavra-chave cabe na largura: Archivo Black ocupa ~0,74 em por letra maiúscula
        fs = min(keysize, int(width / (0.74 * len(w[i]["w"])))) if (k and font == "Archivo Black") else (keysize if k else size)
        st = f"font-size:{fs}px;color:{keycolor if k else color};line-height:{0.9 if k else 1.0};"
        if stack or k:
            st += "display:block;width:100%;"
        spans.append(f'<span id="{sid_w}" class="wd" style="{st}">{txt}</span>')
        t = round(T(i) - t0, 3)
        if k:
            js.append(f'tl.fromTo("#{sid_w}",{{scale:2.4,opacity:0,filter:"blur(18px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.28,ease:"expo.out"}},{max(0, t - 0.04):.3f});')
        else:
            js.append(f'tl.fromTo("#{sid_w}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.16,ease:"power3.out"}},{max(0, t - 0.03):.3f});')
    box = (f'<div id="{sid}" class="txt" style="top:{top}px;left:{left}px;width:{width}px;text-align:{align};font-family:\'{font}\'" '
           f'data-layout-allow-overflow data-layout-allow-overlap>' + " ".join(spans) + "</div>")
    return box, js

def cam(sid, dur, punch=1.1, end=1.07):
    """Câmera: soco no corte e empurrão contínuo."""
    return [f'tl.fromTo("#{sid}",{{scale:{punch}}},{{scale:1,duration:0.22,ease:"power3.out"}},0);',
            f'tl.to("#{sid}",{{scale:{end},duration:{max(0.1, dur - 0.22):.3f},ease:"none"}},0.22);']

def img(id_, src, style):
    return f'<img id="{id_}" src="assets/{src}" style="position:absolute;{style}" alt="">'

def scene(cid, start, end, body, js, bg=BLACK):
    dur = round(end - start, 3)
    doc = f"""<template>
  <style>
#root{{position:absolute;inset:0;overflow:hidden;background:{bg}}}
.cam{{position:absolute;inset:0;transform-origin:50% 45%}}
.txt{{position:absolute;letter-spacing:-0.03em;text-transform:uppercase;line-height:1.0;z-index:5}}
.wd{{display:inline-block;margin:0 10px 6px 0;text-shadow:0 6px 24px rgba(0,0,0,.35)}}
.card{{position:absolute;box-shadow:0 30px 60px rgba(0,0,0,.45);border:14px solid #fff;overflow:hidden}}
.card img{{width:100%;height:100%;object-fit:cover}}
.obj{{filter:drop-shadow(0 30px 30px rgba(0,0,0,.45))}}
.grain{{position:absolute;inset:0;opacity:.10;mix-blend-mode:overlay;background:repeating-linear-gradient(0deg,rgba(255,255,255,.4) 0 1px,transparent 1px 3px)}}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920">
    <div id="{cid}-cam" class="cam">
{body}
    </div>
    <div class="grain"></div>
  </div>
  <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + x for x in cam(cid + "-cam", dur) + js)}
      window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
    open(os.path.join(HERE, "compositions", f"{cid}.html"), "w", encoding="utf-8").write(doc)
    return (cid, start, dur)

os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)
S = []
b = lambda i, off=0.1: round(T(i) - off, 3)

# S1 — "18 HOURS": vulcão sobe do pé do quadro, 18 gigante bate no centro
s, e = 0.0, b(2)
t1, j1 = words_block("s1t", [0, 1], 560, key=(0,), keysize=640, size=170, color=INK, keycolor=AMBER, t0=s, font="League Gothic", stack=True)
body = img("s1-v", "el/vulcao.png", "left:-60px;top:1050px;width:1200px") + "\n" + t1
js = j1 + ['tl.fromTo("#s1-v",{y:500,scale:0.9},{y:0,scale:1,duration:1.6,ease:"power3.out"},0);']
S.append(scene("s1", s, e, body, js))

# S2 — panorâmica da erupção; POMPEII gigante com caixa de seleção (Stripe)
s, e = e, b(10)
t2, j2 = words_block("s2t", list(range(2, 10)), 300, key=(8,), keysize=230, size=82, t0=s)
body = (img("s2-i", "img/cena-01.jpg", "left:0;top:0;height:1920px;width:3440px;max-width:none") + "\n"
        '<div id="s2-dim" style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.65),rgba(0,0,0,.05) 55%)"></div>\n' + t2 +
        '\n<div id="s2-box" style="position:absolute;left:60px;top:430px;width:960px;height:230px;border:4px solid #fff;z-index:6"></div>')
js = j2 + ['tl.fromTo("#s2-i",{x:-300},{x:-1900,duration:%.3f,ease:"none"},0);' % (e - s),
           'tl.fromTo("#s2-box",{scaleX:0,opacity:0},{scaleX:1,opacity:1,duration:0.25,ease:"expo.out"},%.3f);' % (T(8) - s + 0.05)]
S.append(scene("s2", s, e, body, js))

# S3 — papel antigo + cartão de foto inclinado em 3D; NOTHING em vermelho
s, e = e, b(20)
t3, j3 = words_block("s3t", list(range(10, 20)), 1240, key=(16,), keysize=200, size=72, color=BLACK, keycolor=RED, t0=s)
body = (img("s3-bg", "el/fundo-papel-antigo.png", "left:-40px;top:-40px;width:1160px;height:2000px;object-fit:cover") + "\n"
        '<div id="s3-c" class="card" style="left:110px;top:200px;width:860px;height:920px"><img src="assets/img/cena-02.jpg" alt=""></div>\n' + t3)
js = j3 + ['tl.fromTo("#s3-c",{rotationY:-35,rotationZ:-8,y:-900,transformPerspective:1400},{rotationY:8,rotationZ:-3,y:0,duration:0.6,ease:"expo.out"},0);',
           'tl.to("#s3-c",{rotationY:-6,rotationZ:2,duration:%.3f,ease:"sine.inOut"},0.6);' % (e - s - 0.6)]
S.append(scene("s3", s, e, body, js, bg=PAPER))

# S4 — clipe das pedras caindo; palavras despencam de cima com quique
s, e = e, b(23)
spans, js = [], []
for k, i in enumerate((20, 21, 22)):
    spans.append(f'<div id="s4-w{i}" class="txt" style="left:0;width:1080px;text-align:center;top:{420 + k * 260}px;font-family:\'Archivo Black\';font-size:{220 if k != 1 else 120}px;color:{INK if k != 2 else AMBER}">{E(w[i]["w"].upper())}</div>')
    js.append(f'tl.fromTo("#s4-w{i}",{{y:-900,opacity:1}},{{y:0,duration:0.5,ease:"bounce.out"}},{max(0, T(i) - s - 0.05):.3f});')
body = (f'<video id="s4-v" class="clip" src="assets/clips/cena-07.mp4" muted playsinline data-start="0" data-duration="{e - s:.3f}" data-track-index="1" style="position:absolute;left:-1166px;top:0;width:3413px;height:1920px;object-fit:cover"></video>\n'
        '<div style="position:absolute;inset:0;background:rgba(0,0,0,.35)"></div>\n' + "\n".join(spans))
js += [f'tl.fromTo("#s4-cam",{{x:0}},{{x:14,duration:0.05,repeat:{int((e - s) / 0.1)},yoyo:true,ease:"none"}},0.4);']
S.append(scene("s4", s, e, body, js))

# S5 — fundo vermelho, cartão do teto desabando treme; ROOFS / WERE / GROANING
s, e = e, b(26)
t5, j5 = words_block("s5t", [23, 24, 25], 1180, key=(23, 25), keysize=200, size=110, color=BLACK, keycolor=BLACK, t0=s, stack=True)
body = '<div id="s5-c" class="card" style="left:140px;top:180px;width:800px;height:900px"><img src="assets/img/cena-11.jpg" alt=""></div>\n' + t5
js = j5 + ['tl.fromTo("#s5-c",{rotation:12,scale:0.6,opacity:0},{rotation:-4,scale:1,opacity:1,duration:0.35,ease:"back.out(1.6)"},0);',
           'tl.to("#s5-c",{rotation:3,x:10,duration:0.06,repeat:%d,yoyo:true,ease:"none"},0.6);' % int((e - s - 0.6) / 0.06)]
S.append(scene("s5", s, e, body, js, bg=RED))

# S6 — a cidade viva: panorâmica da rua; ALIVE em âmbar; ânforas entram pela direita
s, e = e, b(32)
t6, j6 = words_block("s6t", list(range(26, 32)), 980, key=(31,), keysize=260, size=96, color=INK, keycolor=AMBER, t0=s)
body = (img("s6-i", "img/cena-02.jpg", "left:0;top:0;height:1920px;width:3440px;max-width:none") + "\n"
        '<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(0,0,0,.75),rgba(0,0,0,0) 60%)"></div>\n' + t6 + "\n" +
        img("s6-a", "el/anforas.png", "left:560px;top:1380px;width:560px;z-index:6") )
js = j6 + ['tl.fromTo("#s6-i",{x:-2200},{x:-1300,duration:%.3f,ease:"none"},0);' % (e - s),
           'tl.fromTo("#s6-a",{x:700,rotation:20},{x:0,rotation:-4,duration:0.45,ease:"expo.out"},%.3f);' % (T(31) - s)]
S.append(scene("s6", s, e, body, js))

# S7 — quadriculado: dois bustos se encaram (historiadores discutindo) e o 2000 rola como contador
s, e = e, b(45, 0.15)
t7, j7 = words_block("s7t", list(range(32, 43)), 180, size=70, color=BLACK, t0=s)
body = (img("s7-bg", "el/fundo-quadriculado.png", "left:0;top:0;width:1080px;height:1920px;object-fit:cover") + "\n" + t7 + "\n" +
        img("s7-a", "el/busto-david.png", "left:-80px;top:1050px;width:620px") + "\n" +
        img("s7-b", "el/busto-capacete.png", "left:600px;top:980px;width:520px;transform:scaleX(-1)") + "\n" +
        f'<div id="s7-n" class="txt" style="left:0;width:1080px;text-align:center;top:560px;font-family:\'League Gothic\';font-size:420px;color:{RED}">2000</div>\n'
        f'<div id="s7-y" class="txt" style="left:0;width:1080px;text-align:center;top:930px;font-family:\'Archivo Black\';font-size:110px;color:{BLACK}">YEARS</div>')
js = j7 + ['tl.fromTo("#s7-a",{x:-700},{x:0,duration:0.5,ease:"expo.out"},%.3f);' % (T(38) - s),
           'tl.fromTo("#s7-b",{x:700},{x:0,duration:0.5,ease:"expo.out"},%.3f);' % (T(40) - s),
           'tl.fromTo("#s7-n",{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"},%.3f);' % (T(43) - s - 0.05),
           'tl.fromTo("#s7-y",{opacity:0,y:60},{opacity:1,y:0,duration:0.2},%.3f);' % (T(44) - s),
           'tl.to(["#s7-a","#s7-b"],{y:-20,duration:0.12,repeat:5,yoyo:true,ease:"none"},%.3f);' % (T(40) - s + 0.5)]
S.append(scene("s7", s, e, body, js, bg=PAPER))

# S8 — mancha de tinta vermelha inunda a tela; COULD THEY HAVE LEFT?; a mão aponta para LEFT?
s, e = e, b(49)
t8, j8 = words_block("s8t", [45, 46, 47, 48], 520, key=(48,), keysize=300, size=150, color=BLACK, keycolor=INK, t0=s, stack=True)
body = (img("s8-ink", "el/tinta-vermelha.png", "left:240px;top:660px;width:600px") + "\n" +
        f'<div id="s8-fill" style="position:absolute;inset:0;background:{RED}"></div>\n' + t8 + "\n" +
        img("s8-h", "el/mao-apontando.png", "left:560px;top:1250px;width:600px;z-index:6;transform:rotate(-25deg)"))
js = ['tl.fromTo("#s8-ink",{scale:0.2,rotation:0},{scale:7,rotation:40,duration:0.35,ease:"power3.in"},0);',
      'tl.fromTo("#s8-fill",{opacity:0},{opacity:1,duration:0.05},0.3);'] + j8 + [
      'tl.fromTo("#s8-h",{x:600,y:300},{x:0,y:0,duration:0.4,ease:"expo.out"},%.3f);' % (T(48) - s)]
S.append(scene("s8", s, e, body, js, bg=BLACK))

# S9 — LET'S FOLLOW THE CLOCK + relógio T–18:00 contando; seta desenhada
s, e = e, b(53)
t9, j9 = words_block("s9t", [49, 50, 51, 52], 520, key=(52,), keysize=230, size=110, color=INK, keycolor=AMBER, t0=s)
body = (t9 + f'\n<div id="s9-ck" class="txt" style="left:0;width:1080px;text-align:center;top:1080px;font-family:\'JetBrains Mono\';font-size:170px;color:{INK}">T–18:00</div>\n' +
        img("s9-ar", "el/seta.png", "left:300px;top:1380px;width:520px;filter:invert(1)"))
js = j9 + ['tl.fromTo("#s9-ck",{opacity:0,scaleY:0.2},{opacity:1,scaleY:1,duration:0.25,ease:"expo.out"},%.3f);' % (T(52) - s + 0.2),
           f'tl.fromTo("#s9-ar",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.5,ease:"power2.out"}},{T(52) - s + 0.4:.3f});']
S.append(scene("s9", s, e, body, js))

# S10 — a cidade movimentada: foto em tela cheia com zoom; ROMAN com caixa
s, e = e, b(59)
t10, j10 = words_block("s10t", list(range(53, 59)), 1380, key=(57,), keysize=200, size=90, color=INK, keycolor=RED, t0=s)
body = (img("s10-i", "img/cena-02.jpg", "left:-1180px;top:0;height:1920px;width:3440px;max-width:none") + "\n"
        '<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(0,0,0,.8),rgba(0,0,0,0) 55%)"></div>\n' + t10)
js = j10 + ['tl.fromTo("#s10-i",{scale:1.0},{scale:1.25,duration:%.3f,ease:"none"},0);' % (e - s)]
S.append(scene("s10", s, e, body, js))

# S11 — lista com objetos sobre quadriculado: BAKERIES / WINE BARS / BATHHOUSES
s, e = e, b(63)
items = [(59, "BAKERIES", None, "card"), (60, "WINE BARS", "el/anforas.png", "obj"), (62, "BATHHOUSES", "el/vaso.png", "obj")]
parts, js = [img("s11-bg", "el/fundo-quadriculado.png", "left:0;top:0;width:1080px;height:2200px;object-fit:cover")], []
for k, (i, lab, src, kind) in enumerate(items):
    y = 260 + k * 540
    col = RED if k == 1 else BLACK
    parts.append(f'<div id="s11-l{k}" class="txt" style="left:60px;width:960px;top:{y}px;font-family:\'Archivo Black\';font-size:{min(150, int(960 / (0.74 * len(lab))))}px;color:{col};text-align:{"left" if k % 2 == 0 else "right"}">{lab}</div>')
    if kind == "card":
        parts.append(f'<div id="s11-o{k}" class="card" style="left:560px;top:{y + 150}px;width:440px;height:300px"><img src="assets/img/cena-02.jpg" style="object-position:12% 50%" alt=""></div>')
    else:
        parts.append(img(f"s11-o{k}", src, f"left:{60 if k % 2 else 600}px;top:{y + 120}px;width:400px"))
    t = T(i) - s
    js += [f'tl.fromTo("#s11-l{k}",{{x:{-1100 if k % 2 == 0 else 1100}}},{{x:0,duration:0.3,ease:"expo.out"}},{max(0, t - 0.05):.3f});',
           f'tl.fromTo("#s11-o{k}",{{scale:0,rotation:-20}},{{scale:1,rotation:{(-6, 5, -3)[k]},duration:0.4,ease:"back.out(1.8)"}},{t + 0.12:.3f});']
js.append('tl.to("#s11-cam",{y:-180,duration:%.3f,ease:"none"},0.5);' % (e - s - 0.5))
S.append(scene("s11", s, e, "\n".join(parts), js, bg=PAPER))

# S12 — muros com grafite: papel rasgado sobre a parede, texto em vermelho torto
s, e = e, b(67)
t12, j12 = words_block("s12t", list(range(63, 67)), 680, key=(66,), keysize=200, size=110, color=BLACK, keycolor=RED, t0=s)
body = (img("s12-i", "img/cena-02.jpg", "left:-300px;top:0;height:1920px;width:3440px;max-width:none") + "\n" +
        img("s12-p", "el/papel-rasgado.png", "left:-60px;top:520px;width:1200px;height:900px;object-fit:fill") + "\n" + t12)
js = ['tl.fromTo("#s12-i",{x:0},{x:-400,duration:%.3f,ease:"none"},0);' % (e - s),
      'tl.fromTo("#s12-p",{scaleY:0,rotation:-6},{scaleY:1,rotation:-3,duration:0.3,ease:"expo.out"},0.05);',
      'tl.fromTo("#s12t",{rotation:-3},{rotation:-3,duration:0.01},0);'] + j12
S.append(scene("s12", s, e, body, js))

# S13 — MOUNTAIN gigante atrás do vulcão recortado (texto atrás do objeto), sobre a paisagem
s, e = e, TOTAL
t13a, j13a = words_block("s13a", list(range(67, 72)), 230, size=84, color=INK, t0=s)
t13b, j13b = words_block("s13b", [74, 75, 76], 1620, size=84, color=INK, key=(76,), keysize=120, keycolor=AMBER, t0=s)
body = (img("s13-i", "img/cena-03.jpg", "left:-1180px;top:0;height:1920px;width:3440px;max-width:none") + "\n"
        '<div style="position:absolute;inset:0;background:rgba(0,0,0,.35)"></div>\n' + t13a + "\n" +
        f'<div id="s13-m" class="txt" style="left:-20px;width:1120px;text-align:center;top:600px;font-family:\'League Gothic\';font-size:400px;color:#7fbf4a;z-index:4">MOUNTAIN</div>\n' +
        img("s13-v", "el/vulcao.png", "left:-40px;top:780px;width:1160px;z-index:5") + "\n" + t13b)
js = j13a + j13b + ['tl.fromTo("#s13-i",{scale:1.15},{scale:1,duration:%.3f,ease:"none"},0);' % (e - s),
                    'tl.fromTo("#s13-m",{y:200,opacity:0},{y:0,opacity:1,duration:0.4,ease:"expo.out"},%.3f);' % (T(73) - s - 0.05),
                    'tl.fromTo("#s13-v",{y:400},{y:0,duration:0.6,ease:"expo.out"},%.3f);' % (T(72) - s)]
S.append(scene("s13", s, e, body, js))

# ---------- transições (por cima de tudo): flash, glitch e chicote nas costuras ----------
FX = {"s2": "glitch", "s3": "whip", "s4": "flash", "s5": "glitch", "s6": "whip", "s7": "flash", "s9": "glitch", "s10": "flash", "s11": "whip", "s12": "glitch", "s13": "whip"}
fx_parts, fx_js = [], []
for k, (cid, st, du) in enumerate(S):
    kind = FX.get(cid)
    if not kind:
        continue
    fid = f"fx{k:02d}"
    if kind == "flash":
        fx_parts.append(f'<div id="{fid}" class="clip" data-start="{st}" data-duration="0.2" data-track-index="1" style="position:absolute;inset:0"><div id="{fid}-c" style="position:absolute;inset:0;background:#fff"></div></div>')
        fx_js.append(f'tl.fromTo("#{fid}-c",{{opacity:0.85}},{{opacity:0,duration:0.18,ease:"power2.out"}},{st});')
    elif kind == "glitch":
        bars = "".join(f'<div class="gb" style="top:{y}px;height:{h}px;background:{c}"></div>' for y, h, c in ((180, 60, "rgba(255,0,60,.8)"), (700, 24, "rgba(0,255,240,.8)"), (980, 90, "rgba(255,255,255,.7)"), (1400, 40, "rgba(255,0,60,.8)"), (1650, 30, "rgba(0,255,240,.8)")))
        fx_parts.append(f'<div id="{fid}" class="clip" data-start="{round(st - 0.05, 3)}" data-duration="0.2" data-track-index="1" style="position:absolute;inset:0"><div id="{fid}-c" style="position:absolute;inset:0;mix-blend-mode:screen">{bars}</div></div>')
        fx_js.append(f'tl.fromTo("#{fid}-c",{{x:-60}},{{x:60,duration:0.05,repeat:3,yoyo:true,ease:"none"}},{round(st - 0.05, 3)});')
    elif kind == "whip":
        fx_parts.append(f'<div id="{fid}" class="clip" data-start="{round(st - 0.08, 3)}" data-duration="0.2" data-track-index="1" style="position:absolute;inset:0"><div id="{fid}-c" style="position:absolute;top:0;left:-1080px;width:3240px;height:1920px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent)"></div></div>')
        fx_js.append(f'tl.fromTo("#{fid}-c",{{x:-1500}},{{x:1500,duration:0.18,ease:"power2.inOut"}},{round(st - 0.08, 3)});')
open(os.path.join(HERE, "compositions", "fx.html"), "w", encoding="utf-8").write(
    '<template>\n  <style>\n#root{position:absolute;inset:0;pointer-events:none}\n.gb{position:absolute;left:-100px;width:1280px}\n  </style>\n'
    '  <div id="root" data-composition-id="fx" data-width="1080" data-height="1920">\n    ' + "\n    ".join(fx_parts) +
    '\n  </div>\n  <script>\n      const tl = gsap.timeline({ paused: true });\n      ' + "\n      ".join(fx_js) +
    '\n      window.__timelines["fx"] = tl;\n  </script>\n</template>\n')

# ---------- som: trilha do Pixabay baixa, efeitos nas costuras e nos objetos ----------
SFX = {"whoosh": ("sfx_001.mp3", 2.90, 0.28, 5.5), "impact": ("sfx_002.mp3", 1.85, 0.40, 2.6), "click": ("sfx_003.mp3", 0.05, 0.55, 0.4),
       "riser": ("sfx_004.mp3", 2.65, 0.5, 6.0), "stone": ("sfx_005.mp3", 0.80, 0.55, 3.4)}
cues = [(T(0), "impact"), (T(8), "click"), (T(16), "click"), (T(20), "stone"), (T(22), "stone"), (T(23), "impact"), (T(31), "click"),
        (T(43), "impact"), (S[7][1] + 0.3, "whoosh"), (T(48), "click"), (T(52), "click"), (T(59), "click"), (T(60), "click"), (T(62), "click"),
        (T(66), "click"), (T(73), "impact")]
for cid, st, du in S[1:]:
    if FX.get(cid) == "whip":
        cues.append((st, "whoosh"))
aud = []
for n, (t, kind) in enumerate(sorted(cues)):
    f, peak, vol, flen = SFX[kind]
    start = round(t + 1 / 30 - peak, 3)
    off = 0.0
    if start < 0:
        off, start = -start, 0.0
    aud.append(f'<audio id="sx{n:02d}" class="clip" src="assets/sfx/{f}" data-start="{start}" data-duration="{min(flen - off, TOTAL - start):.3f}" data-media-start="{off:.3f}" data-volume="{vol}" data-track-index="{20 + n % 4}"></audio>')

hosts = [f'<div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:1"></div>' for cid, st, du in S]
hosts.append(f'<div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="position:absolute;inset:0;z-index:5"></div>')
INDEX = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Pompeii reel test</title>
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
      <audio id="voice" class="clip" src="assets/audio/narration.mp3" data-start="{LEAD}" data-duration="{TOTAL - LEAD:.3f}" data-media-start="0" data-volume="1" data-track-index="10"></audio>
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
print(f"duracao {TOTAL}s | cenas {len(S)} | " + " ".join(f"{c}:{d:.1f}s" for c, _, d in S) + f" | efeitos {len(aud)}")
