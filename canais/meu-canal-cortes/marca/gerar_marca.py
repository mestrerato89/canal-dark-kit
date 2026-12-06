r"""Gera avatar (800x800) e banner (2560x1440) do seu canal de cortes.
  python gerar_marca.py "NOME DO CANAL"   -> avatar.png e banner.png nesta pasta
  (ou defina a variável CANAL_NOME). Visual próprio synthwave rosa/ciano; não use logo/arte de terceiros.
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
NOME = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CANAL_NOME", "MEU CANAL")).upper()
F = r"C:\Windows\Fonts"
ROSA, CIANO, ROXO, LARANJA = (255, 46, 147), (0, 229, 255), (106, 27, 154), (255, 154, 60)


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(F, nome), tam)


def neon(base, desenhar, cor, raio=18, vezes=3):
    """Desenha numa camada, borra para fazer o brilho e cola o nítido por cima."""
    cam = Image.new("RGBA", base.size, (0, 0, 0, 0))
    desenhar(ImageDraw.Draw(cam), cor)
    brilho = cam.filter(ImageFilter.GaussianBlur(raio))
    for _ in range(vezes):
        base.alpha_composite(brilho)
    base.alpha_composite(cam)


def gradiente_v(w, h, paradas):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        for i in range(len(paradas) - 1):
            a, ca = paradas[i]; b, cb = paradas[i + 1]
            if a <= t <= b:
                u = (t - a) / (b - a)
                c = tuple(int(ca[k] + (cb[k] - ca[k]) * u) for k in range(3))
                break
        for x in range(w):
            px[x, y] = c
    return img


def avatar():
    n = 800
    img = Image.new("RGBA", (n, n), (8, 0, 20, 255))
    d = ImageDraw.Draw(img)
    for r in range(400, 0, -4):  # fundo radial
        t = r / 400
        d.ellipse([n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r], fill=(int(40 * (1 - t) + 8), int(6 * (1 - t)), int(70 * (1 - t) + 20), 255))
    neon(img, lambda dd, c: dd.ellipse([70, 70, n - 70, n - 70], outline=c, width=14), CIANO, 16, 2)
    f5 = fonte("impact.ttf", 560)
    neon(img, lambda dd, c: dd.text((n / 2, n / 2 - 70), "5", font=f5, fill=c, anchor="mm"), ROSA, 28, 3)
    fs = fonte("arialbd.ttf", 46)
    neon(img, lambda dd, c: dd.text((n / 2, 610), NOME, font=fs, fill=(255, 255, 255, 255), anchor="mm"), CIANO, 10, 1)
    img.convert("RGB").save(os.path.join(AQUI, "avatar.png"), optimize=True)


def banner():
    w, h = 2560, 1440
    img = gradiente_v(w, h, [(0, (14, 2, 38)), (0.35, (60, 10, 100)), (0.52, (214, 40, 140)), (0.58, (255, 140, 60)), (0.58, (10, 0, 24)), (1, (6, 0, 16))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    hor = int(h * 0.58)
    # sol com fendas
    cx, cy, R = w // 2, hor, 430
    sol = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sol)
    ds.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 190, 80, 255))
    for k, y in enumerate(range(hor - 330, hor, 40)):
        ds.rectangle([0, y, w, y + 4 + k * 2], fill=(0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rectangle([0, 0, w, hor], fill=255)
    sol.putalpha(Image.composite(sol.getchannel("A"), Image.new("L", (w, h), 0), mask))
    img.alpha_composite(sol)
    # grade em perspectiva
    cam = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dg = ImageDraw.Draw(cam)
    for i in range(-24, 25):
        dg.line([(w / 2 + i * 60, hor), (w / 2 + i * 330, h)], fill=CIANO + (255,), width=3)
    y, passo = hor, 14
    while y < h:
        dg.line([(0, y), (w, y)], fill=ROSA + (255,), width=3)
        y += passo; passo = int(passo * 1.28) + 1
    cam = cam.filter(ImageFilter.GaussianBlur(1))
    img.alpha_composite(cam)
    # estrelas
    import random
    random.seed(6)
    for _ in range(140):
        x, yy = random.randint(0, w), random.randint(0, int(hor * 0.55))
        d.ellipse([x, yy, x + 3, yy + 3], fill=(255, 255, 255, random.randint(120, 255)))
    # texto na zona segura (1546x423 no centro)
    sombra = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle([w // 2 - 780, h // 2 - 215, w // 2 + 780, h // 2 + 215], fill=(8, 0, 20, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)))
    ft = fonte("impact.ttf", 190)
    neon(img, lambda dd, c: dd.text((w / 2, h / 2 - 40), NOME, font=ft, fill=(255, 255, 255, 255), anchor="mm"), ROSA, 20, 3)
    fs = fonte("arialbd.ttf", 64)
    neon(img, lambda dd, c: dd.text((w / 2, h / 2 + 100), "CORTES  ·  DICAS  ·  CURIOSIDADES DO GTA 6", font=fs, fill=c, anchor="mm"), CIANO, 10, 1)
    img.convert("RGB").save(os.path.join(AQUI, "banner.png"), optimize=True)


if __name__ == "__main__":
    avatar(); banner()
    for n in ("avatar.png", "banner.png"):
        p = os.path.join(AQUI, n); print(n, Image.open(p).size, round(os.path.getsize(p) / 1e6, 2), "MB")
