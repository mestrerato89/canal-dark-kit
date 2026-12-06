import sys
"""Corta respirações e silêncios da narração usando os tempos de cada palavra (Whisper).

Uso: python -I tools/tighten.py <até_segundos> [pasta_saida]  (sem pasta: assets/audio e tools/ do reel)
Em cada vão entre palavras deixa no máximo GAP s (GAP_END depois de ponto/vírgula), tirando o meio do vão,
com fade de 8 ms nas emendas. Grava assets/audio/voz-cortada.wav e tools/words-cut.json (tempos novos).
"""
import json, os, re, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("EPISODIO") or sys.exit("Defina EPISODIO=<pasta do episódio>, ex.: <PASTA_DO_PROJETO>\\canais\\meu-canal-documentario\\episodios\\ep01-tema")
A = os.path.join(EP, "producao", "audio")
UNTIL = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
OUT_A = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "assets", "audio")
OUT_W = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "tools")
# pausas máximas mantidas (o usuário achou 0,06/0,14 justo demais, pouco natural)
SR, GAP, GAP_END, FADE = 48000, 0.16, 0.36, int(0.02 * 48000)

words = [w for w in json.load(open(os.path.join(A, "words.json"), encoding="utf-8")) if w["s"] < UNTIL]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(A, "narration.wav"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, dtype=np.float32)

# trechos a manter: do início da 1ª palavra ao fim da última, removendo o excesso de cada vão
keep = []
a = max(0.0, words[0]["s"] - 0.03)
for w0, w1 in zip(words, words[1:]):
    g = w1["s"] - w0["e"]
    lim = GAP_END if re.search(r"[.,;:!?]$", w0["w"]) else GAP
    if g > lim:
        keep.append((a, w0["e"] + lim / 2))
        a = w1["s"] - lim / 2
keep.append((a, words[-1]["e"] + 0.15))

out, starts, t = [], [], 0.0
for s, e in keep:
    seg = x[int(s * SR):int(e * SR)].copy()
    n = min(FADE, len(seg) // 2)
    seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
    out.append(seg); starts.append((s, e, t)); t += len(seg) / SR
y = np.concatenate(out)

def remap(tt):
    for s, e, o in starts:
        if s - 1e-6 <= tt <= e + 1e-6:
            return round(o + (tt - s), 3)
    # o tempo caiu num vão removido: vai para a emenda mais próxima
    return round(min((abs(tt - s), o) for s, e, o in starts)[1], 3)

new = [{"w": w["w"], "s": remap(w["s"]), "e": remap(w["e"])} for w in words]
os.makedirs(OUT_A, exist_ok=True)
with wave.open(os.path.join(OUT_A, "voz-cortada.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(new, open(os.path.join(OUT_W, "words-cut.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
orig = words[-1]["e"] - words[0]["s"]
print(f"{len(new)} palavras | antes {orig:.1f} s -> depois {t:.1f} s ({100 * (1 - t / orig):.0f}% mais curto) | ultima: {new[-1]['w']} @ {new[-1]['e']}")
