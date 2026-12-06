"""Analise de concorrentes por nicho (etapa 4 do metodo do @CamtoIke), via YouTube Data API v3.
Para cada nicho: acha canais que publicam o formato (2 buscas), pega tamanho, idade e consistencia dos ultimos uploads."""
import csv, json, os, re, statistics, urllib.parse, urllib.request
from collections import Counter
from datetime import datetime, timezone

NICHOS = {
    "A_ultimo_dia": [("the last day of documentary hour by hour", "en"), ("the final hours before disaster explained", "en")],
    "B_historia_inteira": [("the entire history of in minutes", "en"), ("history of a country explained on a map", "en")],
    "C_desastres_es": [("desastres que cambiaron la historia explicado", "es"), ("el ultimo dia de documental historia", "es")],
}

def chave():
    t = open(os.path.join(os.path.join(os.environ.get("CANAL_DARK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")), "_base", "chaves"), "youtube.txt"), encoding="utf-8").read()
    return re.sub(r"^\s*Key\s*:?\s*", "", t).strip()
K = chave()
usado = 0

def api(rota, **p):
    global usado
    p["key"] = K
    try:
        with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + rota + "?" + urllib.parse.urlencode(p), timeout=60) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        print("ERRO", e.code, e.read().decode("utf-8", "ignore").replace(K, "***")[:200]); raise SystemExit(1)
    usado += 100 if rota == "search" else 1
    return d

def segundos(iso):
    h, m, s = (int(x or 0) for x in re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso).groups())
    return h * 3600 + m * 60 + s

agora = datetime.now(timezone.utc)
saida = []
for nicho, consultas in NICHOS.items():
    cont = Counter()
    for q, lang in consultas:
        d = api("search", part="snippet", q=q, type="video", videoDuration="medium", order="relevance",
                maxResults=50, relevanceLanguage=lang)
        for it in d.get("items", []):
            cont[it["snippet"]["channelId"]] += 1
    top = [c for c, _ in cont.most_common(14)]
    chs = api("channels", part="snippet,statistics", id=",".join(top)).get("items", [])
    print(f"\n=== {nicho} | {len(cont)} canais distintos | cota ~{usado}")
    for c in chs:
        cid = c["id"]
        st = c["statistics"]
        subs = int(st.get("subscriberCount", 0)) if not st.get("hiddenSubscriberCount") else -1
        idade = (agora - datetime.fromisoformat(c["snippet"]["publishedAt"].replace("Z", "+00:00"))).days
        try:
            ids = [i["contentDetails"]["videoId"] for i in
                   api("playlistItems", part="contentDetails", playlistId="UU" + cid[2:], maxResults=12)["items"]]
            vs = api("videos", part="statistics,contentDetails,snippet", id=",".join(ids))["items"]
        except SystemExit:
            continue
        vs.sort(key=lambda v: v["snippet"]["publishedAt"], reverse=True)
        longos = [int(v["statistics"].get("viewCount", 0)) for v in vs if segundos(v["contentDetails"]["duration"]) >= 240]
        ultimo = datetime.fromisoformat(vs[0]["snippet"]["publishedAt"].replace("Z", "+00:00")) if vs else None
        med = int(statistics.median(longos)) if longos else 0
        linha = {"nicho": nicho, "canal": c["snippet"]["title"], "inscritos": subs, "idade_dias": idade,
                 "videos": int(st.get("videoCount", 0)), "longos_nos_ultimos_12": len(longos),
                 "mediana_views_longos": med, "dias_desde_ultimo_upload": (agora - ultimo).days if ultimo else -1,
                 "pais": c["snippet"].get("country", ""), "link": "https://www.youtube.com/channel/" + cid}
        saida.append(linha)
        print("%-28s | %8d subs | %4dd | %4d vids | mediana longos %8d | ult. upload ha %3dd | %s" % (
            linha["canal"][:28], subs, idade, linha["videos"], med, linha["dias_desde_ultimo_upload"], linha["pais"]))

base = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(base, "concorrentes.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(saida[0])); w.writeheader(); w.writerows(saida)
print("\ncota usada ~", usado)
