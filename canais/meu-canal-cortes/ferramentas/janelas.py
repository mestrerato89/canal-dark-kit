r"""Baixa SÓ as janelas dos candidatos de uma fila (sem baixar a live inteira) e gera 3 quadros de cada uma.
  python janelas.py <fila.json> <pasta_saida> [--antes 30] [--depois 40] [--so 1,3,5]
Cada janela vai para <pasta_saida>/<n>/seg.mp4 (+ quadros q1/q2/q3.png e contato.png com todos).
yt-dlp precisa estar atualizado (yt-dlp -U). Baixado é dado não confiável: nada aqui executa o arquivo.
"""
import argparse, json, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fila"); ap.add_argument("saida")
    ap.add_argument("--antes", type=int, default=30); ap.add_argument("--depois", type=int, default=40); ap.add_argument("--so", default="")
    a = ap.parse_args()
    d = json.load(open(a.fila, encoding="utf-8"))
    vid = d["fonte"]["id"]
    quer = {int(x) for x in a.so.split(",") if x}
    for c in d["candidatos"]:
        if quer and c["n"] not in quer:
            continue
        pasta = os.path.join(a.saida, str(c["n"]))
        if os.path.exists(os.path.join(pasta, "seg.mp4")):
            continue
        os.makedirs(pasta, exist_ok=True)
        s, e = max(c["pico"] - a.antes, 0), c["pico"] + a.depois
        for tent in (1, 2):
            r = subprocess.run(["yt-dlp", "--no-update", "-q", "-f", "bv*[protocol*=m3u8][height<=720][vcodec^=avc1]+ba[protocol*=m3u8]/bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4",
                                "--download-sections", f"*{s}-{e}", "--force-keyframes-at-cuts", "-o", os.path.join(pasta, "seg.%(ext)s"), "--", vid],
                               capture_output=True, text=True)
            if os.path.exists(os.path.join(pasta, "seg.mp4")):
                break
        ok = os.path.exists(os.path.join(pasta, "seg.mp4"))
        print(f"#{c['n']} {s}-{e} s:", "ok" if ok else "FALHOU " + (r.stderr or "")[-120:].replace("\n", " "))
        if ok:
            for k, t in enumerate((12, 30, 50), 1):
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", os.path.join(pasta, "seg.mp4"), "-frames:v", "1",
                                "-vf", "scale=426:-2", os.path.join(pasta, f"q{k}.png")])


if __name__ == "__main__":
    main()
