r"""Corte DINÂMICO 9:16 (formato "opinião + gameplay", referência: corte de opinião de outro canal, 22/11/2026).
Fala (vídeo de rosto) + cobertura de gameplay, trocando layout a cada 2-4 s no ritmo da fala:
  ROSTO (tela cheia) | ZOOM (punch-in no rosto) | DIVIDIDO (rosto em cima, jogo embaixo) | JOGO (tela cheia, zoom lento)
Transições: corte seco (padrão) e RASGO DE PAPEL (0,6 s, cena nova em P&B com retícula dentro do rasgo) nas palavras de impacto.
Legenda amarela com contorno preto, 2-5 palavras, no meio da tela.

Uso (python do estúdio):
  C:\estudio-criativos\venv\Scripts\python.exe dinamico.py --fala op.mp4 --ini 337.5 --fim 400 \
      --jogo gp1.mp4 --jogo gp2.mp4 --rasgo "não gostei,triste" --out pasta [--rosto 0.5,0.42] [--jogo-crop x,y,w,h]
"""
import argparse, json, os, random, subprocess, sys
import numpy as np
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cortar import palavras_janela, cens, t_ass, grupos_legenda, LEGENDA_ESTILO, TITULO_ESTILO, TITULO_SEG, titulo_eventos, sub_filtro  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
W, H, FPS = 1080, 1920, 30
RASGO_S = 0.6


class Leitor:
    """Lê quadros de um vídeo em sequência (decodifica com ffmpeg a 30 fps, 1920x1080)."""
    def __init__(self, path, ini, crop=None):
        vf = f"fps={FPS},scale=1920:1080"
        if crop:
            x, y, w, h = crop
            vf = f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y},fps={FPS},scale=1920:1080"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", path, "-vf", vf, "-f", "rawvideo",
                                   "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
        self.ult = np.zeros((1080, 1920, 3), np.uint8)

    def ler(self):
        b = self.p.stdout.read(1920 * 1080 * 3)
        if len(b) == 1920 * 1080 * 3:
            self.ult = np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
        return self.ult

    def fechar(self):
        self.p.kill()


def recorte(img, cx, cy, w, h, ow, oh):
    """Recorta (w,h) centrado em (cx,cy) px, preso dentro do quadro, e redimensiona para (ow,oh)."""
    ih, iw = img.shape[:2]
    w, h = min(w, iw), min(h, ih)
    x0 = int(min(max(cx - w / 2, 0), iw - w)); y0 = int(min(max(cy - h / 2, 0), ih - h))
    return cv2.resize(img[y0:y0 + int(h), x0:x0 + int(w)], (ow, oh), interpolation=cv2.INTER_CUBIC)


def compor(tipo, rosto, jogo, rx, ry, prog):
    if tipo == "ROSTO":
        return recorte(rosto, rx, ry + 60, 608, 1080, W, H)
    if tipo == "ZOOM":
        return recorte(rosto, rx, ry, 450, 800, W, H)
    if tipo == "DIVIDIDO":
        cima = recorte(rosto, rx, ry + 40, 1012, 900, W, 960)
        z = 1.0 + 0.06 * prog
        # 880: foge da facecam no canto direito; y até ~840 px: corta a legenda do jogo e o minimapa
        baixo = clarear(recorte(jogo, 880, 450, 922 / z, 820 / z, W, 960))  # y 40-860: sem bússola no topo
        return np.vstack([cima, baixo])
    z = 1.0 + 0.10 * prog  # JOGO: zoom lento
    return clarear(recorte(jogo, 960, 450, 461 / z, 820 / z, W, H))


def clarear(img):
    """Cenas noturnas do jogo ficam escuras no celular: levanta sombras sem estourar o claro."""
    if not hasattr(clarear, "lut"):
        x = np.arange(256) / 255.0
        clarear.lut = np.clip((x ** 0.8) * 255 * 1.05, 0, 255).astype(np.uint8)
    return cv2.LUT(img, clarear.lut)


# ---------- rasgo de papel ----------
def _borda(seed, amp):
    r = np.random.default_rng(seed)
    v = np.cumsum(r.normal(0, 1, H))
    v = cv2.GaussianBlur((v - np.linspace(v[0], v[-1], H)).reshape(-1, 1).astype(np.float32), (1, 31), 0).ravel()
    v = v / (np.abs(v).max() + 1e-6) * amp
    v += r.normal(0, amp * 0.12, H)  # serrilhado fino
    return v


def preparar_rasgo(seed):
    yy = np.arange(H)
    inclina = (yy - H / 2) * 0.06
    return dict(e=_borda(seed, 38), d=_borda(seed + 1, 38), e2=_borda(seed + 2, 10), d2=_borda(seed + 3, 10), inc=inclina)


def reticula(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.5) * 1.5 + 0.5, 0, 1)
    if not hasattr(reticula, "thr"):
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        k = 2 * np.pi / 9
        u, v = (x + y) * 0.7071, (x - y) * 0.7071
        reticula.thr = ((np.sin(u * k) * np.sin(v * k)) + 1) / 2
    out = np.where(g > reticula.thr, 235, 20).astype(np.uint8)
    out = cv2.GaussianBlur(out, (3, 3), 0)
    return cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)


def quadro_rasgo(fundo, novo, f, n, R):
    t = (f + 1) / n
    # meia-largura: abre devagar até ~230 px (faixa rasgada visível, como na referência) e no fim cobre a tela
    abre = 230 * (1 - (1 - min(t / 0.7, 1)) ** 2) + (max(t - 0.7, 0) / 0.3) ** 2 * 560
    cx = W / 2 + R["inc"]
    xe = cx - abre - R["e"] * min(1, t * 3); xd = cx + abre + R["d"] * min(1, t * 3)
    x = np.arange(W)[None, :]
    dentro = (x > xe[:, None]) & (x < xd[:, None])
    papel = (x > (xe - 16 - np.abs(R["e2"]))[:, None]) & (x < (xd + 16 + np.abs(R["d2"]))[:, None]) & ~dentro
    out = fundo.copy()
    out[papel] = (245, 245, 240)
    out[dentro] = reticula(novo)[dentro]
    # sombra leve na borda do papel
    sh = cv2.GaussianBlur(papel.astype(np.float32), (0, 0), 6)[..., None]
    return np.clip(out * (1 - 0.25 * sh * (~papel)[..., None]), 0, 255).astype(np.uint8)


# ---------- plano de tomadas ----------
def planejar(pal, dur, rasgos, seed):
    rnd = random.Random(seed)
    ciclo = ["ROSTO", "DIVIDIDO", "JOGO", "ZOOM", "DIVIDIDO", "ROSTO", "JOGO", "DIVIDIDO", "ZOOM", "JOGO"]
    cortes = [0.0]
    alvo = rnd.uniform(2.2, 3.6)
    rasgo_em = set()
    txt = [p["w"].lower().strip(".,!?") for p in pal]
    usados = set()
    for i, p in enumerate(pal):
        frase = " ".join(txt[i:i + 3])
        hit = next((r for r in rasgos if r not in usados and frase.startswith(r)), None)
        if hit and dur - p["s"] > 2:
            # rasgo é a VIRADA do assunto: entra exatamente na palavra; se houver corte colado antes, ele cede
            usados.add(hit)
            if p["s"] - cortes[-1] < 1.2 and len(cortes) > 1:
                cortes.pop()
            cortes.append(p["s"]); rasgo_em.add(len(cortes) - 1); alvo = rnd.uniform(2.2, 3.6); continue
        if p["e"] - cortes[-1] >= alvo and dur - p["e"] > 1.5:
            cortes.append(p["e"]); alvo = rnd.uniform(2.2, 3.6)
    cortes.append(dur)
    tomadas, k = [], 0
    for j in range(len(cortes) - 1):
        tipo = ciclo[k % len(ciclo)]; k += 1
        if j in rasgo_em:
            tipo = "JOGO"  # o rasgo revela o jogo em tela cheia
        tomadas.append(dict(a=cortes[j], b=cortes[j + 1], tipo=tipo, rasgo=j in rasgo_em))
    return tomadas


def casar_cenas(tom, pal, cenas):
    """cenas = [(palavra, arquivo, seg)]: tomada cuja fala cita a palavra mostra aquela cena (ROSTO/ZOOM viram DIVIDIDO)."""
    livres = list(cenas)
    for t in tom:
        fala = " ".join(p["w"].lower() for p in pal if t["a"] - 0.2 <= p["s"] < t["b"])
        c = next((c for c in livres if c[0] in fala), None)
        if c:
            livres.remove(c)
            t["cena"] = [c[1], c[2]]
            if t["tipo"] in ("ROSTO", "ZOOM"):
                t["tipo"] = "DIVIDIDO"


def legenda(path, pal, hook=""):
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
           "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: Cap,{LEGENDA_ESTILO},5,110,110,0,1\n"
           + TITULO_ESTILO + "\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    # enquanto a manchete está no meio (primeiros TITULO_SEG s), a legenda desce para y=1300 (era 1420, invadia a faixa do nome/descrição do TikTok; ordem 06/12/2026); depois volta ao meio
    ev = [f"Dialogue: 0,{t_ass(a)},{t_ass(b)},Cap,,0,0,0,,{{\\pos(540,{1300 if hook and a < TITULO_SEG else 960})}}{txt}"
          for a, b, txt in grupos_legenda(pal)]
    if hook:
        ev += titulo_eventos(hook, 960)
    open(path, "w", encoding="utf-8").write(cab + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fala", required=True); ap.add_argument("--ini", type=float, required=True); ap.add_argument("--fim", type=float, required=True)
    ap.add_argument("--jogo", action="append", required=True, help="vídeo de gameplay (repetível); opcional @inicio_em_s")
    ap.add_argument("--jogo-crop", default=None, help="área útil do gameplay x,y,w,h (fração), p/ tirar facecam/HUD")
    ap.add_argument("--rosto", default="0.5,0.42", help="centro do rosto no vídeo de fala (fração x,y)")
    ap.add_argument("--rasgo", default="", help="palavras/expressões que disparam o rasgo, separadas por vírgula")
    ap.add_argument("--out", default="out"); ap.add_argument("--nome", default="dinamico"); ap.add_argument("--modelo", default="medium")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--hook", default="", help='título-manchete da SITUAÇÃO (ex.: "DEPOIS DE 40H DE GTA 6 ELE ACHOU O DEFEITO"), no meio da tela')
    ap.add_argument("--cena", action="append", default=[], help='cena casada com a fala: "palavra=arquivo@seg" (repetível)')
    r = ap.parse_args()
    os.makedirs(r.out, exist_ok=True)
    dur = r.fim - r.ini
    cache = os.path.join(r.out, r.nome + ".palavras.json")
    if os.path.exists(cache):
        pal = json.load(open(cache, encoding="utf-8"))
    else:
        pal = palavras_janela(r.fala, r.ini, r.fim, "pt", r.modelo)
        pal = [dict(w=cens(p["w"]), s=round(p["s"] - r.ini, 3), e=round(min(p["e"], r.fim) - r.ini, 3)) for p in pal if p["s"] < r.fim]
        json.dump(pal, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    rasgos = [x.strip().lower() for x in r.rasgo.split(",") if x.strip()]
    tom = planejar(pal, dur, rasgos, r.seed)
    cenas = []
    for c in r.cena:  # "palavra=arquivo@seg"
        k, v = c.split("=", 1); arq, s = v.rsplit("@", 1)
        cenas.append((k.strip().lower(), arq, float(s)))
    casar_cenas(tom, pal, cenas)
    json.dump(tom, open(os.path.join(r.out, r.nome + ".tomadas.json"), "w", encoding="utf-8"), indent=1)
    legenda(os.path.join(r.out, r.nome + ".ass"), pal, r.hook)

    rx, ry = [float(v) for v in r.rosto.split(",")]; rx *= 1920; ry *= 1080
    crop = [float(v) for v in r.jogo_crop.split(",")] if r.jogo_crop else None
    fontes = []
    for j in r.jogo:
        p, s = j.rsplit("@", 1) if "@" in j else (j, "0")
        fontes.append([p, float(s)])
    fala = Leitor(r.fala, r.ini)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", str(r.ini), "-t", f"{dur:.2f}", "-i", r.fala,
                            "-filter_complex", f"[0:v]{sub_filtro(r.nome + '.ass', r.out)},fade=t=out:st={dur - 0.4:.2f}:d=0.4[v]",
                            "-map", "[v]", "-map", "1:a:0", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={dur - 0.4:.2f}:d=0.4",
                            "-c:v", "libx264", "-preset", "faster", "-crf", "21", "-maxrate", "2500k", "-bufsize", "5000k",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", r.nome + ".mp4"],
                           stdin=subprocess.PIPE, cwd=r.out)
    ultimo = np.zeros((H, W, 3), np.uint8)
    fi = 0  # índice da fonte de jogo
    total = int(round(dur * FPS))
    f = 0
    for n, t in enumerate(tom):
        usa_jogo = t["tipo"] in ("DIVIDIDO", "JOGO")
        jl = None
        if usa_jogo and t.get("cena"):
            jl = Leitor(t["cena"][0], t["cena"][1], crop)
        elif usa_jogo:
            p, s = fontes[fi % len(fontes)]
            jl = Leitor(p, s, crop)
            fontes[fi % len(fontes)][1] = s + (t["b"] - t["a"]) + 4  # avança na fonte: nunca repete cena
            fi += 1
        nf = int(round(t["b"] * FPS)) - int(round(t["a"] * FPS))
        R = preparar_rasgo(r.seed + n) if t["rasgo"] else None
        fundo = ultimo.copy()
        nr = int(RASGO_S * FPS)
        for k in range(nf):
            if f >= total:
                break
            ro = fala.ler()
            jo = jl.ler() if jl else None
            q = compor(t["tipo"], ro, jo, rx, ry, k / max(nf - 1, 1))
            if R is not None and k < nr:
                q = quadro_rasgo(fundo, q, k, nr, R)
            enc.stdin.write(q.tobytes()); ultimo = q; f += 1
        if jl:
            jl.fechar()
    while f < total:
        enc.stdin.write(ultimo.tobytes()); f += 1
    enc.stdin.close(); enc.wait(); fala.fechar()
    print("ok", os.path.join(r.out, r.nome + ".mp4"), f"{dur:.1f}s", len(tom), "tomadas:", ", ".join(f"{t['a']:.1f}{'*' if t['rasgo'] else ''} {t['tipo']}" for t in tom))


if __name__ == "__main__":
    main()
