r"""Acha momentos fortes em lives LONGAS (horas) sem baixar o vídeo: usa só o áudio.
  C:\estudio-criativos\venv\Scripts\python.exe picos.py <audio> [--top 15] [--janela 45] [--modelo medium]
1) mede o volume por segundo em streaming (não carrega 10 h na memória);
2) pontua cada trecho pelo pico de volume em relação ao volume local (mediana de ±3 min);
3) transcreve na GPU só a janela de cada pico e conta palavras de reação;
4) grava picos.md e picos.json (início, fim, nota, texto) na pasta do áudio.
Depois: baixar só o trecho do vídeo (yt-dlp --download-sections) e rodar cortar.py.
"""
import argparse, json, os, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cortar  # noqa: E402  (configura as DLLs da GPU)

SR = 8000


def rms_por_segundo(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], stdout=subprocess.PIPE)
    out, resto = [], b""
    while True:
        b = p.stdout.read(SR * 4 * 60)
        if not b:
            break
        b = resto + b
        n = len(b) // 4 // SR * SR * 4
        resto = b[n:]
        x = np.frombuffer(b[:n], np.float32).reshape(-1, SR)
        out.append(np.sqrt((x ** 2).mean(1)))
    return np.concatenate(out) + 1e-9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("--top", type=int, default=15); ap.add_argument("--janela", type=float, default=45)
    ap.add_argument("--modelo", default="medium"); ap.add_argument("--lang", default="pt"); ap.add_argument("--espaco", type=float, default=180)
    a = ap.parse_args()
    r = rms_por_segundo(a.audio)
    n = len(r)
    # suaviza em 5 s e compara com a mediana local de ±3 min
    k = 5
    s = np.convolve(r, np.ones(k) / k, mode="same")
    z = np.zeros(n)
    passo = 60
    for i in range(0, n, passo):
        a0, a1 = max(0, i - 180), min(n, i + passo + 180)
        loc = s[a0:a1]; med = np.median(loc); mad = np.median(np.abs(loc - med)) + 1e-9
        z[i:i + passo] = (s[i:i + passo] - med) / (1.4826 * mad)
    ordem = np.argsort(-z)
    picos = []
    for i in ordem:
        if all(abs(i - p) >= a.espaco for p in picos):
            picos.append(int(i))
        if len(picos) >= a.top * 2:
            break
    res = []
    for p in picos:
        ini = max(0, p - 20); fim = min(n, ini + a.janela)
        pal = cortar.palavras_janela(a.audio, ini, fim, a.lang, a.modelo)
        txt = " ".join(x["w"] for x in pal).lower()
        hype = sum(txt.count(h) for h in cortar.HYPE)
        nota = float(z[p]) + 2.0 * hype + 0.3 * len(pal) / a.janela * 10
        res.append(dict(pico=p, ini=ini, fim=fim, z=round(float(z[p]), 1), hype=hype, nota=round(nota, 1), texto=txt[:260]))
    res.sort(key=lambda e: -e["nota"])
    res = res[: a.top]
    d = os.path.dirname(os.path.abspath(a.audio))
    json.dump(res, open(os.path.join(d, "picos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def t(x):
        return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{int(x % 60):02d}"
    with open(os.path.join(d, "picos.md"), "w", encoding="utf-8") as f:
        for i, e in enumerate(res, 1):
            f.write(f"- #{i} {t(e['ini'])}–{t(e['fim'])} (pico {t(e['pico'])}) nota {e['nota']} z {e['z']} hype {e['hype']}: {e['texto']}\n")
    print(open(os.path.join(d, "picos.md"), encoding="utf-8").read())


if __name__ == "__main__":
    main()
