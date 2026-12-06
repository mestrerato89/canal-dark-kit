import csv, os, sys
from collections import Counter

nome = sys.argv[1] if len(sys.argv) > 1 else "nichos_candidatos.csv"
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), nome)
r = list(csv.DictReader(open(p, encoding="utf-8-sig")))
print(len(r), "canais")
print(Counter(x["consulta"] for x in r).most_common(10))
print()
for x in r[:70]:
    print("%-26s | %6d subs | %3dd | %3d vids | %8d | %d | %s | %s | %s" % (
        x["canal"][:26], int(x["inscritos"]), int(x["dias_de_canal"]), int(x["videos_no_canal"]),
        int(x["melhor_video_views"]), int(x["videos_>=100k"]), x["idioma_busca"], x["pais"],
        x["melhor_video"][:55]))
