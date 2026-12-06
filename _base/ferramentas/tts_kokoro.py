import sys
"""Narra sections.json com Kokoro (voz local grátis) -> sec-XX.wav. Depois rode build_audio.py.
Uso: python -E -P tts_kokoro.py [voz] [velocidade]   (padrão am_michael 1.0, escolhida pelo usuário em 04/11)"""
import json, os, re, sys
import numpy as np, soundfile as sf
from kokoro import KPipeline

EP = os.environ.get("EPISODIO") or sys.exit("Defina EPISODIO=<pasta do episódio>, ex.: <PASTA_DO_PROJETO>\\canais\\meu-canal-documentario\\episodios\\ep01-tema")
A = os.path.join(EP, "producao", "audio")
VOICE = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
# números por extenso só para a fala (o texto do roteiro e as legendas continuam com algarismos)
SAY = [(r"\bAugust 24\b", "August twenty-fourth"), (r"\bOctober 17\b", "October seventeenth"),
       (r"\bOctober 2023\b", "October twenty twenty-three"), (r"\b1863\b", "eighteen sixty-three"),
       (r"\b1980\b", "nineteen eighty"), (r"\b2018\b", "twenty eighteen"), (r"\b2024\b", "twenty twenty-four"),
       (r"\b2\.8\b", "two point eight"), (r"\b38 percent\b", "thirty-eight percent"),
       (r"\byear 62\b", "year sixty-two"), (r"\byear 79\b", "year seventy-nine")]

def spoken(t):
    for a, b in SAY:
        t = re.sub(a, b, t)
    return t

p = KPipeline(lang_code="a" if VOICE[0] == "a" else "b")
for s in json.load(open(os.path.join(A, "sections.json"), encoding="utf-8")):
    t = spoken(s["text"])
    left = re.findall(r"\d+", t)
    audio = np.concatenate([a for _, _, a in p(t, voice=VOICE, speed=SPEED, split_pattern=r"\n+")])
    sf.write(os.path.join(A, f"sec-{s['index']:02d}.wav"), audio, 24000)
    print(f"sec-{s['index']:02d} {s['title']}: {len(audio) / 24000:.1f} s", "| algarismos restantes:" if left else "", *left)
