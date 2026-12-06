import sys
import json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel

EP = os.environ.get("EPISODIO") or sys.exit("Defina EPISODIO=<pasta do episódio>, ex.: <PASTA_DO_PROJETO>\\canais\\meu-canal-documentario\\episodios\\ep01-tema")
A = os.path.join(EP, "producao", "audio")
GAP = 0.7

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())

secs = json.load(open(os.path.join(A, "sections.json"), encoding="utf-8"))
sr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                     "-of", "csv=p=0", os.path.join(A, "sec-00.wav")], capture_output=True, text=True).stdout.strip()
sil = os.path.join(A, "gap.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={sr}:cl=mono", "-t", str(GAP),
                "-c:a", "pcm_s16le", sil], check=True)

lst = os.path.join(A, "concat.txt")
t = 0.0
offsets = []
with open(lst, "w") as f:
    for i, s in enumerate(secs):
        p = os.path.join(A, f"sec-{i:02d}.wav")
        d = dur(p)
        offsets.append({"index": i, "marker": s["marker"], "title": s["title"], "start": round(t, 3), "end": round(t + d, 3)})
        f.write("file '" + p.replace("\\", "/") + "'\n")
        t += d
        if i < len(secs) - 1:
            f.write("file '" + sil.replace("\\", "/") + "'\n")
            t += GAP
out = os.path.join(A, "narration.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", out], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", out, "-c:a", "libmp3lame", "-b:a", "128k", os.path.join(A, "narration.mp3")], check=True)
json.dump(offsets, open(os.path.join(A, "section-times.json"), "w"), indent=2)
print("duracao total:", round(dur(out), 1), "s")

raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", out, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, language="en", word_timestamps=True, vad_filter=False)
words, sentences = [], []
for sg in segs:
    sentences.append({"s": round(sg.start, 2), "e": round(sg.end, 2), "t": sg.text.strip()})
    for w in sg.words or []:
        words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
# o Whisper às vezes parte números ("2" + ",000", "2" + ".8"): junta de volta para os índices das palavras não se deslocarem
import re as _re
merged = []
for wd in words:
    if merged and _re.match(r"^[.,]\d", wd["w"]) and _re.search(r"\d$", merged[-1]["w"]):
        merged[-1] = {"w": merged[-1]["w"] + wd["w"], "s": merged[-1]["s"], "e": wd["e"]}
    else:
        merged.append(wd)
words = merged
json.dump(words, open(os.path.join(A, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump(sentences, open(os.path.join(A, "sentences.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("palavras:", len(words), "| frases:", len(sentences))
