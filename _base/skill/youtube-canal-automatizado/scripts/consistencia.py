"""Para canais candidatos: ultimos 12 uploads -> views, duracao, cadencia (consistencia vs. vitoria isolada)."""
import csv, json, os, re, statistics, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

def chave():
    t = open(os.path.join(os.path.join(os.environ.get("CANAL_DARK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")), "_base", "chaves"), "youtube.txt"), encoding="utf-8").read()
    return re.sub(r"^\s*Key\s*:?\s*", "", t).strip()
K = chave()

def api(rota, **p):
    p["key"] = K
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + rota + "?" + urllib.parse.urlencode(p), timeout=60) as r:
        return json.load(r)

def segundos(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    h, mi, s = (int(x or 0) for x in m.groups())
    return h * 3600 + mi * 60 + s

alvo = [n.strip().lower() for n in sys.argv[1:]]
base = os.path.dirname(os.path.abspath(__file__))
linhas = list(csv.DictReader(open(os.path.join(base, "nichos_longos.csv"), encoding="utf-8-sig")))
for x in linhas:
    if x["canal"].strip().lower() not in alvo:
        continue
    cid = x["link"].rsplit("/", 1)[1]
    up = "UU" + cid[2:]
    itens = api("playlistItems", part="contentDetails", playlistId=up, maxResults=12)["items"]
    ids = [i["contentDetails"]["videoId"] for i in itens]
    vs = api("videos", part="statistics,contentDetails,snippet", id=",".join(ids))["items"]
    vs.sort(key=lambda v: v["snippet"]["publishedAt"], reverse=True)
    views = [int(v["statistics"].get("viewCount", 0)) for v in vs]
    durs = [segundos(v["contentDetails"]["duration"]) for v in vs]
    datas = [datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00")) for v in vs]
    span = max((datas[0] - datas[-1]).days, 1)
    longos = [v for v, d in zip(views, durs) if d >= 240]
    print("%s | %s subs | %d dias de canal" % (x["canal"], x["inscritos"], int(x["dias_de_canal"])))
    print("   ultimos %d: mediana de views %d | media %d | maior %d | %d longos (>4min), duracao mediana %d min | ~%.1f videos/semana"
          % (len(vs), statistics.median(views), statistics.mean(views), max(views), len(longos),
             statistics.median(durs) / 60, len(vs) / span * 7))
    print("   views (mais novo -> mais antigo):", views)
