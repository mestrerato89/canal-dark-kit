r"""Corrige a GRAFIA dos nomes próprios que o Whisper escreve errado (Anjer -> "anger", Berouw -> "berau"...),
mantendo os tempos. Só troca o texto das palavras; algarismos do Whisper ficam como estão (padrão do canal).

Uso: defina EPISODIO=<pasta do episódio> e rode  python -I corrige_nomes.py [nome1 nome2 ...]
(lê e regrava producao/audio/words.json; guarda words-whisper.json como original). Nomes extras na linha de comando
entram na lista ALVOS (grafia do roteiro, em minúsculas).
Rode ANTES de tighten.py, para a legenda e as âncoras saírem com a grafia do roteiro.
Correção manual de uma palavra: ache-a pelo CONTEÚDO (vizinhas), nunca por índice fixo (lição de 07/11).
"""
import json, os, re, sys, difflib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EP = os.environ.get("EPISODIO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
A = os.path.join(EP, "producao", "audio")
# grafia do roteiro (minúsculas) que pode substituir o que o Whisper ouviu
ALVOS = {"rodrigues", "wallis", "ferzenaar", "bal", "anjer", "norham", "wooldridge", "generaal", "loudon", "loudon's",
         "telok", "betong", "berouw", "strait", "buitenzorg", "mathurin", "lindeman", "krakatoa", "lampong", "there",
         "sumatra", "batavia", "rakata", "anak", "krakatau", "poughkeepsie", "schooners", "gasometer"}
ALVOS |= {a.lower() for a in sys.argv[1:]}

orig_path = os.path.join(A, "words-whisper.json")
if not os.path.exists(orig_path):
    json.dump(json.load(open(os.path.join(A, "words.json"), encoding="utf-8")), open(orig_path, "w", encoding="utf-8"), ensure_ascii=False)
words = json.load(open(orig_path, encoding="utf-8"))

ref_raw = []
for t in open(os.path.join(A, "narration.txt"), encoding="utf-8").read().replace("’", "'").split():
    # nome composto com hífen (Gouverneur-Generaal): o Whisper separa em 2 palavras
    partes = t.split("-")
    ref_raw += partes if len(partes) > 1 and all(p[:1].isupper() for p in partes) else [t]
norm = lambda t: re.sub(r"[^a-z0-9']", "", t.lower().replace("’", "'"))
R = [norm(x) for x in ref_raw]
W = [norm(w["w"]) for w in words]
limpa = lambda t: re.sub(r"^[^A-Za-z0-9']+|[^A-Za-z0-9']+$", "", t)

trocas = 0
for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, R, W, autojunk=False).get_opcodes():
    if op != "replace" or not all(R[i] in ALVOS for i in range(a1, a2)):
        continue
    if any(re.search(r"\d", W[j]) for j in range(b1, b2)):
        continue
    novos = [limpa(ref_raw[i]) for i in range(a1, a2)]
    slots = list(range(b1, b2))
    if len(novos) == len(slots):
        pares = zip(slots, novos)
    elif len(slots) == 1:
        pares = [(slots[0], " ".join(novos))]
    else:
        print("  ignorado (contagem diferente):", novos, [words[j]["w"] for j in slots])
        continue
    for j, n in pares:
        pont = re.search(r"[^A-Za-z0-9']*$", words[j]["w"]).group(0)
        print(f"  {words[j]['w']!r:18} -> {n + pont!r}")
        words[j] = {**words[j], "w": n + pont}
        trocas += 1

json.dump(words, open(os.path.join(A, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("trocas:", trocas)
