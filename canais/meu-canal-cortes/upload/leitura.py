"""Leitura do canal Meu Canal de Cortes pela YouTube API (SOMENTE LEITURA; envio é pelo Studio).
Rodar SEM -I (as bibliotecas Google estão no site do usuário):
  python leitura.py auth                 # autorização, uma vez: abre o navegador; escolher o canal Meu Canal de Cortes
  python leitura.py canal                # confere o canal autorizado
  python leitura.py listar               # TODOS os vídeos do canal, inclusive privados e agendados (id, estado, publishAt, views)
  python leitura.py relatorio [ini] [fim]  # Analytics por vídeo: views, minutos, % assistido, inscritos ganhos, origem do tráfego
O token fica em <PASTA_DO_PROJETO>\\_base\\chaves\\youtube-token-meu-canal-cortes.json (ignorado pelo git, nunca impresso).
Escopos: youtube.readonly + yt-analytics.readonly (não dá para enviar nem apagar nada com este token).
"""
import datetime
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
RAIZ_PROJETO = os.environ.get("CANAL_DARK") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
CHAVES = os.path.join(RAIZ_PROJETO, "_base", "chaves")
CANAL_ID = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # meu-canal-cortes
TOKEN = os.path.join(CHAVES, f"youtube-token-{CANAL_ID}.json")
# credencial própria deste canal, se existir (client_secret_meu-canal-cortes.json); senão a padrão do projeto
SECRET = os.path.join(CHAVES, f"client_secret_{CANAL_ID}.json")
if not os.path.exists(SECRET):
    SECRET = os.path.join(CHAVES, "client_secret.json")
AQUI = os.path.dirname(os.path.abspath(__file__))
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]


def credenciais():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from google_auth_oauthlib.flow import InstalledAppFlow
    cred = Credentials.from_authorized_user_file(TOKEN, SCOPES) if os.path.exists(TOKEN) else None
    if not cred or not cred.valid:
        if cred and cred.expired and cred.refresh_token:
            cred.refresh(Request())
        else:
            if not os.path.exists(SECRET):
                raise SystemExit(f"Falta {SECRET}.")
            cred = InstalledAppFlow.from_client_secrets_file(SECRET, SCOPES).run_local_server(port=0)
        with open(TOKEN, "w", encoding="utf-8") as f:
            f.write(cred.to_json())
    return cred


def yt():
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=credenciais())


def ya():
    from googleapiclient.discovery import build
    return build("youtubeAnalytics", "v2", credentials=credenciais())


def canal():
    r = yt().channels().list(part="snippet,statistics,contentDetails", mine=True).execute()
    if not r.get("items"):
        raise SystemExit("Esta conta não tem canal.")
    c = r["items"][0]
    print(c["snippet"]["title"], c["snippet"].get("customUrl", ""), c["id"], "|", c["statistics"].get("subscriberCount"), "inscritos |",
          c["statistics"].get("videoCount"), "vídeos")
    return c


def listar():
    s = yt()
    c = s.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        p = dict(part="contentDetails", playlistId=up, maxResults=50)
        if tok:
            p["pageToken"] = tok
        r = s.playlistItems().list(**p).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    out = []
    for i in range(0, len(ids), 50):
        for v in s.videos().list(part="snippet,status,statistics,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
            out.append(dict(id=v["id"], estado=v["status"]["privacyStatus"], publishAt=v["status"].get("publishAt", ""),
                            views=int(v["statistics"].get("viewCount", 0)), likes=int(v["statistics"].get("likeCount", 0)),
                            comentarios=int(v["statistics"].get("commentCount", 0)), duracao=v["contentDetails"]["duration"],
                            titulo=v["snippet"]["title"], publicado=v["snippet"]["publishedAt"]))
    out.sort(key=lambda x: x["publishAt"] or x["publicado"])
    json.dump(out, open(os.path.join(AQUI, "videos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for v in out:
        print(f'{v["id"]} {v["estado"]:8} {v["publishAt"][:16] or "-":16} views {v["views"]:>6} | {v["titulo"][:60]}')
    return out


def relatorio(ini=None, fim=None):
    hoje = datetime.date.today()
    fim = fim or hoje.isoformat()
    ini = ini or (hoje - datetime.timedelta(days=7)).isoformat()
    videos = listar()
    ids = [v["id"] for v in videos if v["estado"] == "public"]
    if not ids:
        print("sem vídeo público ainda"); return
    a = ya()
    print(f"\nAnalytics {ini} a {fim} (atraso de 1–2 dias)")
    try:
        r = a.reports().query(ids="channel==MINE", startDate=ini, endDate=fim,
                              metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained",
                              dimensions="video", filters="video==" + ",".join(ids), sort="-views").execute()
        for row in r.get("rows", []):
            print(f"{row[0]} views {row[1]:>6} min {row[2]:>6} dur.média {row[3]:>4}s %assistido {row[4]:>5.1f} inscritos+ {row[5]}")
        if not r.get("rows"):
            print("(sem dados ainda)")
        t = a.reports().query(ids="channel==MINE", startDate=ini, endDate=fim, metrics="views", dimensions="insightTrafficSourceType", sort="-views").execute()
        print("origem do tráfego:", [(x[0], x[1]) for x in t.get("rows", [])])
    except Exception as e:
        print("Analytics falhou:", str(e)[:300])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "auth":
        credenciais(); print("Autorizado. Token salvo em", TOKEN); canal()
    elif a[0] == "canal":
        canal()
    elif a[0] == "listar":
        listar()
    elif a[0] == "relatorio":
        relatorio(*(a[1:3]))
    else:
        raise SystemExit(__doc__)
