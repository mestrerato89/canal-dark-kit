import sys
import json, os, re

W = sys.argv[1]  # caminho do roteiro do episódio (roteiro-<tema>.md)
EP = os.environ.get("EPISODIO") or sys.exit("Defina EPISODIO=<pasta do episódio>, ex.: <PASTA_DO_PROJETO>\\canais\\meu-canal-documentario\\episodios\\ep01-tema")
OUT = os.path.join(EP, "producao", "audio")
os.makedirs(OUT, exist_ok=True)

t = open(W, encoding="utf-8").read()
a = t.index("## ROTEIRO (narração)")
b = t.index("## PLANO DE CENAS")
body = t[a:b].splitlines()

sections, cur = [], None
for line in body:
    s = line.strip()
    m = re.match(r"\*\*\[(.+?)\]\s*(.*?)\*\*$", s)
    if m:
        cur = {"marker": m.group(1), "title": m.group(2), "lines": []}
        sections.append(cur)
        continue
    if cur is None or not s or s.startswith("---") or s.startswith("#"):
        continue
    cur["lines"].append(s)

out = []
for i, sec in enumerate(sections):
    text = " ".join(sec["lines"])
    text = text.replace("**", "")
    out.append({"index": i, "marker": sec["marker"], "title": sec["title"], "text": text})

json.dump(out, open(os.path.join(OUT, "sections.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
full = "\n\n".join(s["text"] for s in out)
open(os.path.join(OUT, "narration.txt"), "w", encoding="utf-8").write(full)
for s in out:
    print(s["index"], s["marker"], "|", s["title"], "|", len(s["text"].split()), "palavras")
print("TOTAL palavras:", len(full.split()))
