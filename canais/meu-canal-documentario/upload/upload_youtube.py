"""Envio para o canal Meu Canal Documentário (YouTube Data API v3).

Uso (rodar SEM -I, porque as bibliotecas estão no site do usuário):
  python upload_youtube.py auth                    # autorização (uma vez): abre o navegador
  python upload_youtube.py canal                   # confere em qual canal a conta está logada
  python upload_youtube.py mostrar pompeia.json    # mostra o que vai subir, sem enviar
  python upload_youtube.py enviar pompeia.json longo   # envia um item (sempre PRIVADO)

Regras:
- As credenciais ficam em <PASTA_DO_PROJETO>\\_base\\chaves\\ (client_secret.json e youtube-token.json) (pasta ignorada pelo git; nunca commitar).
- O envio é sempre privado. Público ou agendado se escolhe no YouTube Studio, depois de conferir.
- Todo vídeo vai marcado como conteúdo sintético (containsSyntheticMedia).
- O resultado (id e link) fica em enviados.json, e {LONGO_URL} nas descrições é trocado pelo link do longo.
"""
import json
import os
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ_PROJETO = os.environ.get("CANAL_DARK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
CHAVES = os.path.join(RAIZ_PROJETO, "_base", "chaves")
SECRET = os.path.join(CHAVES, "client_secret.json")
CANAL_ID = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # ex.: meu-canal-documentario
TOKEN = os.path.join(CHAVES, f"youtube-token-{CANAL_ID}.json")  # um token por canal
AQUI = os.path.dirname(os.path.abspath(__file__))
ENVIADOS = os.path.join(AQUI, "enviados.json")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]


def ler_enviados():
    """enviados.json = {tema: {longo|S1|S2|S3: {id, url, titulo}}}. Migra o formato antigo (plano, só do EP01 = pompeia)."""
    env = json.load(open(ENVIADOS, encoding="utf-8")) if os.path.exists(ENVIADOS) else {}
    if any(isinstance(v, dict) and "id" in v for v in env.values()):  # formato antigo (corrigido em 10/11)
        env = {"pompeia": env}
    # chaves com "_" são arquivo (ex.: _apagados_api_11-11), não vídeos ativos (corrigido em 12/11)
    return {k: v for k, v in env.items() if not k.startswith("_")}


def analytics():
    from googleapiclient.discovery import build
    servico()  # garante token válido
    from google.oauth2.credentials import Credentials
    return build("youtubeAnalytics", "v2", credentials=Credentials.from_authorized_user_file(TOKEN, SCOPES))


def relatorio(inicio, fim):
    """Métricas por vídeo enviado + curva de retenção do longo."""
    import datetime
    ya = analytics()
    yt = servico()
    todos = ler_enviados()
    ids = {v["id"]: f"{tema[:8]}-{k}" for tema, e in todos.items() for k, v in e.items()}
    longos = {tema: e["longo"] for tema, e in todos.items() if "longo" in e}
    print(f"Período: {inicio} a {fim} (o Analytics tem 1–2 dias de atraso)\n")
    st = yt.videos().list(part="statistics,status", id=",".join(ids)).execute()
    for i in st.get("items", []):
        s = i["statistics"]
        print(f"{ids[i['id']]:6} {i['status']['privacyStatus']:8} views {s.get('viewCount', 0):>6}  likes {s.get('likeCount', 0):>4}  coment. {s.get('commentCount', 0):>3}")
    met = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained"
    try:
        r = ya.reports().query(ids="channel==MINE", startDate=inicio, endDate=fim, metrics=met,
                               dimensions="video", filters="video==" + ",".join(ids)).execute()
        print("\nvídeo   views  min.assist  dur.média(s)  %assistido  inscritos+")
        for row in r.get("rows", []):
            print(f"{ids.get(row[0], row[0]):6} {row[1]:>6} {row[2]:>10} {row[3]:>13} {row[4]:>10.1f} {row[5]:>10}")
        if not r.get("rows"):
            print("\n(sem dados de Analytics ainda no período)")
    except Exception as e:
        print("\nAnalytics por vídeo falhou:", str(e)[:300])
    for m in ("videoThumbnailImpressions,videoThumbnailImpressionsClickRate",):
        try:
            r = ya.reports().query(ids="channel==MINE", startDate=inicio, endDate=fim, metrics=m,
                                   dimensions="video", filters="video==" + ",".join(ids)).execute()
            print("\nImpressões e CTR da thumbnail:")
            for row in r.get("rows", []):
                print(f"  {ids.get(row[0], row[0]):6} impressões {row[1]}  CTR {row[2]}%")
            if not r.get("rows"):
                print("  (sem dados ainda)")
        except Exception as e:
            print("\nImpressões/CTR não disponíveis pela API:", str(e)[:200])
    for tema, lg in longos.items():
        try:
            r = ya.reports().query(ids="channel==MINE", startDate=inicio, endDate=fim,
                                   metrics="audienceWatchRatio,relativeRetentionPerformance",
                                   dimensions="elapsedVideoTimeRatio", filters="video==" + lg["id"]).execute()
            rows = r.get("rows", [])
            print(f"\nRetenção do longo {tema} (posição no vídeo → % ainda assistindo):")
            for row in rows[::5]:
                print(f"  {row[0] * 100:5.0f}%  {row[1] * 100:6.1f}%")
            if not rows:
                print("  (sem dados ainda)")
        except Exception as e:
            print("\nRetenção falhou:", str(e)[:200])
        try:
            r = ya.reports().query(ids="channel==MINE", startDate=inicio, endDate=fim, metrics="views",
                                   dimensions="insightTrafficSourceType", filters="video==" + lg["id"],
                                   sort="-views").execute()
            print(f"\nDe onde veio o público do longo {tema}:")
            for row in r.get("rows", []):
                print(f"  {row[0]:25} {row[1]}")
        except Exception as e:
            print("\nOrigem do tráfego falhou:", str(e)[:200])


def servico():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    cred = None
    if os.path.exists(TOKEN):
        cred = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if not cred or not cred.valid:
        if cred and cred.expired and cred.refresh_token:
            cred.refresh(Request())
        else:
            if not os.path.exists(SECRET):
                raise SystemExit(f"Falta {SECRET}. Baixe a credencial 'App para computador' do Google Cloud e salve com esse nome.")
            cred = InstalledAppFlow.from_client_secrets_file(SECRET, SCOPES).run_local_server(port=0)
        with open(TOKEN, "w", encoding="utf-8") as f:
            f.write(cred.to_json())
    return build("youtube", "v3", credentials=cred)


def carregar(meta):
    p = meta if os.path.isabs(meta) else os.path.join(AQUI, meta)
    d = json.load(open(p, encoding="utf-8"))
    tema = os.path.splitext(os.path.basename(p))[0]  # pompeia.json -> pompeia
    todos = ler_enviados()
    env = todos.setdefault(tema, {})  # só os envios DESTE episódio
    longo = env.get("longo", {}).get("url", "{LONGO_URL}")
    for k, it in d["itens"].items():
        it["descricao"] = it["descricao"].replace("{LONGO_URL}", longo)
        it["arquivo"] = os.path.join(d["pasta"], it["arquivo"])
        if it.get("thumb"):
            it["thumb"] = os.path.join(d["pasta"], it["thumb"])
    d["_todos"] = todos
    return d, env


def mostrar(meta):
    d, env = carregar(meta)
    for k, it in d["itens"].items():
        ok = "existe" if os.path.exists(it["arquivo"]) else "NAO ACHEI"
        print(f"=== {k} ({ok}; {'já enviado: ' + env[k]['url'] if k in env else 'não enviado'})")
        print("Título:", it["titulo"], f"({len(it['titulo'])} car.)")
        print("Arquivo:", it["arquivo"])
        print("Thumb:", it.get("thumb", "—"))
        print("Tags:", ", ".join(it["tags"]))
        print(it["descricao"], "\n")


def enviar(meta, chave):
    from googleapiclient.http import MediaFileUpload
    d, env = carregar(meta)
    it = d["itens"][chave]
    if chave in env:
        raise SystemExit(f"{chave} já foi enviado: {env[chave]['url']}")
    if "{LONGO_URL}" in it["descricao"]:
        raise SystemExit("A descrição ainda tem {LONGO_URL}: envie o longo primeiro.")
    yt = servico()
    corpo = {
        "snippet": {"title": it["titulo"], "description": it["descricao"], "tags": it["tags"],
                    "categoryId": d.get("categoria", "27"), "defaultLanguage": "en",
                    "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True, "embeddable": True},
    }
    if it.get("publicar_em"):  # agendamento: fica privado até a hora (UTC) e o YouTube publica sozinho
        corpo["status"]["publishAt"] = it["publicar_em"]
    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(it["arquivo"], chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        st, resp = req.next_chunk()
        if st:
            print(f"  {int(st.progress() * 100)}%")
    vid = resp["id"]
    url = f"https://youtu.be/{vid}"
    print("Enviado (privado):", url)
    if it.get("thumb"):
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(it["thumb"])).execute()
            print("Thumbnail aplicada")
        except Exception as e:  # canal não verificado por telefone não aceita thumb personalizada
            print("Thumbnail NÃO aplicada (verifique o canal por telefone em youtube.com/verify):", str(e)[:200])
    env[chave] = {"id": vid, "url": url, "titulo": it["titulo"]}  # env é d["_todos"][tema]
    json.dump(d["_todos"], open(ENVIADOS, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def canal():
    yt = servico()
    r = yt.channels().list(part="snippet,statistics", mine=True).execute()
    for c in r.get("items", []):
        print(c["snippet"]["title"], c["snippet"].get("customUrl", ""), c["statistics"].get("subscriberCount"), "inscritos")
    if not r.get("items"):
        print("Esta conta ainda não tem canal.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "auth":
        servico(); print("Autorizado. Token salvo em", TOKEN)
    elif a[0] == "relatorio":  # python upload_youtube.py relatorio [AAAA-MM-DD início] [AAAA-MM-DD fim]
        import datetime
        hoje = datetime.date.today()
        relatorio(a[1] if len(a) > 1 else "2026-11-06", a[2] if len(a) > 2 else str(hoje))
    elif a[0] == "canal":
        canal()
    elif a[0] == "mostrar":
        mostrar(a[1])
    elif a[0] == "thumb":  # python upload_youtube.py thumb pompeia.json longo
        from googleapiclient.http import MediaFileUpload
        d, env = carregar(a[1])
        servico().thumbnails().set(videoId=env[a[2]]["id"], media_body=MediaFileUpload(d["itens"][a[2]]["thumb"])).execute()
        print("Thumbnail aplicada em", env[a[2]]["url"])
    elif a[0] == "enviar":
        enviar(a[1], a[2])
    else:
        raise SystemExit(__doc__)
