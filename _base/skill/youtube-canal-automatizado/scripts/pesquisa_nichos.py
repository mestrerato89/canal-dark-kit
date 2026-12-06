"""Pesquisa de nichos por outliers (metodo do @CamtoIke), via YouTube Data API v3.

Criterios: canal criado ha ate MAX_CANAL_DIAS dias, menos de MAX_INSCRITOS inscritos,
com pelo menos um video >= MIN_VIEWS publicado nos ultimos JANELA_DIAS dias.
A chave fica em Canal-Dark/_base/chaves/youtube.txt e nunca e impressa.
"""
import csv, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

MODO = sys.argv[1] if len(sys.argv) > 1 else "any"   # "any" ou "medium" (videos de 4 a 20 min)
JANELA_DIAS = 120
MAX_CANAL_DIAS = 135
MAX_INSCRITOS = 100_000
MIN_VIEWS = 100_000 if MODO == "any" else 50_000     # videos longos viralizam menos; limite menor

# (consulta, idioma)  - evita saude, financas, juridico, infantil e pessoas reais
CONSULTAS = [
    ("ancient history documentary", "en"), ("forgotten empires explained", "en"),
    ("mythology explained", "en"), ("medieval history", "en"), ("world war 2 untold story", "en"),
    ("space explained", "en"), ("black holes universe documentary", "en"),
    ("deep ocean creatures", "en"), ("dinosaurs documentary", "en"), ("how it works engineering", "en"),
    ("megaprojects engineering", "en"), ("architecture history", "en"), ("geography explained maps", "en"),
    ("why countries collapsed", "en"), ("company rise and fall documentary", "en"),
    ("technology explained", "en"), ("AI tools explained", "en"), ("science facts explained", "en"),
    ("physics explained simply", "en"), ("lost civilizations", "en"), ("ancient egypt", "en"),
    ("roman empire", "en"), ("vikings history", "en"), ("cold war history", "en"),
    ("mysteries of the universe", "en"), ("planets solar system", "en"), ("evolution animals documentary", "en"),
    ("car engineering history", "en"), ("airplanes aviation documentary", "en"),
    ("trains railways history", "en"), ("weird laws history", "en"), ("inventions that changed the world", "en"),
    ("language and etymology explained", "en"), ("philosophy explained", "en"),
    ("video game history", "en"), ("movie behind the scenes history", "en"),
    ("historia documentario", "pt"), ("curiosidades ciencia", "pt"), ("espaco universo explicado", "pt"),
    ("mitologia explicada", "pt"), ("imperios antigos", "pt"), ("tecnologia explicada", "pt"),
    ("guerra historia", "pt"), ("engenharia como funciona", "pt"), ("animais curiosidades", "pt"),
    ("historia del mundo documental", "es"), ("ciencia explicada", "es"), ("misterios del universo", "es"),
    ("imperios antiguos", "es"), ("tecnologia explicada", "es"),
]

# sinais para REVISAR (nao exclui; so marca): saude, financas, juridico, infantil, pessoas reais
RISCO = re.compile(r"(health|cancer|diet|weight loss|doctor|medic|invest|stock|crypto|money|retire|mortgage|"
                   r"lawyer|legal|kids|children|nursery|cartoon for|saude|dieta|investimento|dinheiro|"
                   r"aposentad|crian[cç]a|infantil|salud|dinero|ni[nñ]os)", re.I)

def chave():
    p = os.path.join(os.path.join(os.environ.get("CANAL_DARK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..")), "_base", "chaves"), "youtube.txt")
    t = open(p, encoding="utf-8").read()
    return re.sub(r"^\s*Key\s*:?\s*", "", t).strip()

K = chave()
usado = 0
if MODO != "any":   # economiza cota: 26 EN + 6 PT + 6 ES
    en = [c for c in CONSULTAS if c[1] == "en"][:26]
    pt = [c for c in CONSULTAS if c[1] == "pt"][:6]
    es = [c for c in CONSULTAS if c[1] == "es"][:6]
    CONSULTAS = en + pt + es

def api(rota, **params):
    global usado
    params["key"] = K
    url = "https://www.googleapis.com/youtube/v3/" + rota + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            dados = json.load(r)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "ignore").replace(K, "***")
        print("ERRO API", e.code, corpo[:300]);
        if e.code in (403, 429): sys.exit(1)
        return {}
    usado += 100 if rota == "search" else 1
    return dados

def em_lotes(lista, n=50):
    for i in range(0, len(lista), n):
        yield lista[i:i + n]

agora = datetime.now(timezone.utc)
apos = (agora - timedelta(days=JANELA_DIAS)).strftime("%Y-%m-%dT%H:%M:%SZ")

videos = {}   # id -> dict
for q, lang in CONSULTAS:
    extra = {} if MODO == "any" else {"videoDuration": MODO}
    d = api("search", part="snippet", q=q, type="video", order="viewCount", publishedAfter=apos,
            maxResults=50, relevanceLanguage=lang, **extra)
    for it in d.get("items", []):
        videos[it["id"]["videoId"]] = {"canal": it["snippet"]["channelId"], "titulo": it["snippet"]["title"],
                                       "consulta": q, "lang": lang}
    print(f"busca '{q}' ({lang}) -> {len(d.get('items', []))} videos | cota usada ~{usado}", flush=True)

ids = list(videos)
for lote in em_lotes(ids):
    d = api("videos", part="statistics,contentDetails", id=",".join(lote))
    for it in d.get("items", []):
        v = videos[it["id"]]
        v["views"] = int(it["statistics"].get("viewCount", 0))
        v["dur"] = it["contentDetails"]["duration"]

por_canal = {}
for vid, v in videos.items():
    if v.get("views", 0) >= MIN_VIEWS:
        por_canal.setdefault(v["canal"], []).append((v["views"], vid, v["titulo"], v["consulta"], v["lang"]))

canais = {}
for lote in em_lotes(list(por_canal)):
    d = api("channels", part="snippet,statistics", id=",".join(lote))
    for it in d.get("items", []):
        canais[it["id"]] = it

linhas = []
for cid, vids in por_canal.items():
    c = canais.get(cid)
    if not c: continue
    st = c["statistics"]
    if st.get("hiddenSubscriberCount"): continue
    subs = int(st.get("subscriberCount", 0))
    criado = datetime.fromisoformat(c["snippet"]["publishedAt"].replace("Z", "+00:00"))
    idade = (agora - criado).days
    if subs >= MAX_INSCRITOS or idade > MAX_CANAL_DIAS: continue
    vids.sort(reverse=True)
    top = vids[0]
    texto = c["snippet"]["title"] + " " + " ".join(x[2] for x in vids)
    linhas.append({
        "canal": c["snippet"]["title"], "link": "https://www.youtube.com/channel/" + cid,
        "inscritos": subs, "dias_de_canal": idade, "videos_no_canal": int(st.get("videoCount", 0)),
        "views_totais": int(st.get("viewCount", 0)), "videos_>=100k": len(vids),
        "melhor_video_views": top[0], "melhor_video": top[2], "link_video": "https://youtu.be/" + top[1],
        "consulta": top[3], "idioma_busca": top[4], "pais": c["snippet"].get("country", ""),
        "revisar_risco": "SIM" if RISCO.search(texto) else "",
    })

linhas.sort(key=lambda x: x["melhor_video_views"], reverse=True)
saida = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "nichos_candidatos.csv" if MODO == "any" else "nichos_longos.csv")
if linhas:
    with open(saida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0])); w.writeheader(); w.writerows(linhas)
print(f"\nVideos analisados: {len(videos)} | canais candidatos: {len(linhas)} | cota usada ~{usado}")
print("CSV:", saida)
