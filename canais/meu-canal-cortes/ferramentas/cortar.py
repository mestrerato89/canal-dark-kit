r"""Corte vertical (9:16) para Shorts/TikTok. Roda com o python do estúdio:
  C:\estudio-criativos\venv\Scripts\python.exe cortar.py momentos <video> [--top 6] [--lang pt]
  C:\estudio-criativos\venv\Scripts\python.exe cortar.py cortar <video> --pick 2 --hook "texto" [--out pasta] [--ate SEGUNDO] [--modelo medium]
Regras do canal em ..\REGRAS-CORTES.md (7 a 45 s, crédito, sem esconder marca do criador).
v2 (20/11/2026): legenda do corte transcrita de novo só na janela, com modelo maior (--modelo, padrão medium);
--ate encurta o fim do corte (ex.: antes de um palavrão); palavrões na legenda viram P****; fade de 0,4 s no fim.
"""
import argparse, json, os, re, subprocess, sys, textwrap
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def _dlls_cuda():
    """Usa a GPU: aponta para as DLLs cuBLAS/cuDNN instaladas por pip (nvidia-cublas-cu12, nvidia-cudnn-cu12) no venv."""
    import glob
    for sp in [p for p in sys.path if p.endswith("site-packages")]:
        for b in glob.glob(os.path.join(sp, "nvidia", "*", "bin")):
            try:
                os.add_dll_directory(b)
            except Exception:
                pass
            os.environ["PATH"] = b + os.pathsep + os.environ.get("PATH", "")


_dlls_cuda()
SR = 16000
HYPE = ["caramba", "meu deus", "nossa", "não acredito", "que isso", "insano", "absurdo", "impressionante", "loucura",
        "socorro", "uau", "polícia", "explodiu", "olha isso", "mano", "gente", "oh my god", "no way", "holy", "insane",
        "crazy", "wtf", "rockstar", "lucia", "jason"]
PALAVROES = ["porra", "caralho", "merda", "puta", "foda", "fdp", "buceta", "cacete"]


def cens(w):
    for p in PALAVROES:
        w = re.sub(r"\b" + p + r"\b", lambda m: m.group(0)[0] + "*" * (len(m.group(0)) - 1), w, flags=re.I)
    return w


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def audio_pcm(path, ini=None, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ini is not None:
        cmd += ["-ss", str(ini)]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", str(dur)]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def modelo_whisper(nome):
    from faster_whisper import WhisperModel
    try:
        return WhisperModel(nome, device="cuda", compute_type="float16")
    except Exception:
        return WhisperModel(nome, device="cpu", compute_type="int8")


def transcrever(path, lang):
    cache = path + ".words.json"
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    from faster_whisper import WhisperModel
    m = modelo_whisper("small")
    try:
        segs, _ = m.transcribe(audio_pcm(path), language=lang, word_timestamps=True, vad_filter=True)
        segs = list(segs)
    except Exception:
        m = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(audio_pcm(path), language=lang, word_timestamps=True, vad_filter=True)
        segs = list(segs)
    out = [dict(s=s.start, e=s.end, t=s.text.strip(), w=[dict(w=w.word.strip(), s=w.start, e=w.end) for w in (s.words or [])]) for s in segs]
    json.dump(out, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def palavras_vtt(vtt, base, ini, fim):
    """Palavras com tempo por palavra a partir da legenda automática do YouTube (.vtt pt-orig), tempos absolutos da live;
    `base` = início (em s) do arquivo seg.mp4 dentro da live; devolve tempos relativos ao seg (como palavras_janela)."""
    import re
    ptn = re.compile(r"<(\d+):(\d+):(\d+\.\d+)><c>\s*([^<]*)</c>")
    palavras = {}
    texto = open(vtt, encoding="utf-8").read()
    for bloco in texto.split("\n\n"):
        m = re.match(r"(\d+):(\d+):(\d+\.\d+) -->", bloco)
        if not m:
            continue
        t0 = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        for lin in bloco.split("\n")[1:]:
            if "<c>" not in lin:
                continue
            primeira = re.sub(r"<[^>]+>", "", lin.split("<", 1)[0]).strip()
            if primeira:
                palavras.setdefault(round(t0, 2), primeira)
            for h, mi, sg, w in ptn.findall(lin):
                if w.strip():
                    palavras.setdefault(round(int(h) * 3600 + int(mi) * 60 + float(sg), 2), w.strip())
    import html  # 29/11/2026: a legenda do YouTube traz "&gt;&gt;" (troca de falante) e "[&nbsp;__&nbsp;]" (palavrão): limpar
    for t in list(palavras):
        w = html.unescape(palavras[t]).replace("\xa0", " ").replace(">>", "").strip()
        if not w or w.startswith("[") or w.endswith("]"):
            del palavras[t]
        else:
            palavras[t] = w
    ts = sorted(t for t in palavras if base + ini - 0.05 <= t <= base + fim)
    out = []
    for k, t in enumerate(ts):
        fimw = ts[k + 1] if k + 1 < len(ts) else t + 0.4
        out.append(dict(w=palavras[t], s=t - base, e=min(fimw, t + 0.8) - base))
    return out


def palavras_janela(path, ini, fim, lang, nome):
    """Transcreve só a janela do corte com o modelo escolhido; tempos relativos ao vídeo inteiro.
    Se CORTE_VTT (legenda automática do YouTube) e CORTE_BASE estiverem definidos, usa as palavras da legenda do YouTube."""
    if os.environ.get("CORTE_VTT"):
        pv = palavras_vtt(os.environ["CORTE_VTT"], float(os.environ.get("CORTE_BASE", "0")), ini, fim)
        if len(pv) >= 5:
            return pv
    from faster_whisper import WhisperModel
    x = audio_pcm(path, ini, fim - ini)
    try:
        m = modelo_whisper(nome)
        segs = list(m.transcribe(x, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)[0])
    except Exception:  # CUDA sem a biblioteca cublas: cai para a CPU
        m = WhisperModel(nome, device="cpu", compute_type="int8")
        segs = list(m.transcribe(x, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)[0])
    return [dict(w=w.word.strip(), s=ini + w.start, e=ini + w.end) for s in segs for w in (s.words or [])]


def momentos(path, top, lang, janela=25.0):
    x = audio_pcm(path)
    n = len(x) // (SR // 2)
    rms = np.sqrt((x[: n * (SR // 2)].reshape(n, SR // 2) ** 2).mean(1)) + 1e-9
    med = np.median(rms); mad = np.median(np.abs(rms - med)) + 1e-9
    z = (rms - med) / (1.4826 * mad)
    segs = transcrever(path, lang)
    dur = len(x) / SR
    cands = []
    for ini in np.arange(0, max(dur - janela, 1), 5.0):
        fim = ini + janela
        i0, i1 = int(ini * 2), int(fim * 2)
        pico = float(z[i0:i1].max()) if i1 > i0 else 0
        txt = " ".join(s["t"] for s in segs if s["s"] >= ini and s["e"] <= fim).lower()
        hype = sum(txt.count(h) for h in HYPE)
        dens = len(txt.split()) / janela
        cands.append((pico * 1.0 + hype * 1.5 + dens * 0.5, ini, fim, pico, hype, txt))
    cands.sort(reverse=True)
    esc = []
    for sc, ini, fim, pico, hype, txt in cands:
        if all(abs(ini - e["ini"]) >= janela for e in esc):
            a = min(segs, key=lambda s: abs(s["s"] - ini))["s"] if segs else ini
            b = min(segs, key=lambda s: abs(s["e"] - fim))["e"] if segs else fim
            if b - a < 7: b = a + 12
            if b - a > 45: b = a + 45
            esc.append(dict(n=len(esc) + 1, ini=round(a, 2), fim=round(b, 2), nota=round(sc, 1), pico=round(pico, 1), hype=hype, texto=txt[:140]))
        if len(esc) >= top:
            break
    d = os.path.dirname(os.path.abspath(path))
    json.dump(esc, open(os.path.join(d, "candidatos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(os.path.join(d, "candidatos.md"), "w", encoding="utf-8") as f:
        for e in esc:
            f.write(f"- #{e['n']} {e['ini']}–{e['fim']} s ({e['fim'] - e['ini']:.0f} s) nota {e['nota']} (pico {e['pico']}, hype {e['hype']}): {e['texto']}\n")
    print(open(os.path.join(d, "candidatos.md"), encoding="utf-8").read())


LEGENDA_ESTILO = "Arial Black,80,&H0000F0FF,&H000000FF,&H00000000,&H64000000,1,0,0,0,94,100,0,0,1,7,2"  # amarela, contorno preto


def grupos_legenda(pal, max_pal=4, max_span=0.9):
    """Blocos legíveis e sincronizados: até 4 palavras / 0,9 s de fala; quebra em pontuação e pausa > 0,35 s.
    Cada bloco fica no ar de sua 1ª palavra até o início do próximo (nunca sobrepõe), mínimo 0,45 s se houver espaço."""
    grupos, g = [], []
    for i, w in enumerate(pal):
        prox = pal[i + 1] if i + 1 < len(pal) else None
        g.append(w)
        if (len(g) >= max_pal or w["w"].endswith((".", "?", "!", ",")) or (prox and prox["s"] - w["e"] > 0.35)
                or (prox and prox["e"] - g[0]["s"] > max_span)):
            grupos.append(g); g = []
    if g:
        grupos.append(g)
    out = []
    for i, g in enumerate(grupos):
        ini = g[0]["s"]; fim = g[-1]["e"] + 0.3
        if i + 1 < len(grupos):
            fim = min(max(fim, ini + 0.45), grupos[i + 1][0]["s"] - 0.01)
        out.append((ini, max(fim, ini + 0.15), " ".join(x["w"] for x in g)))
    return out


def t_ass(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")  # Montserrat-Bold.ttf (título)
TITULO_SEG = 5.0  # a manchete some depois de 5 s, com fade
LEG_MARGEM_BAIXO = 540  # zona segura de baixo: TikTok/Shorts cobrem ~480 px finais com nome, descrição e botões
SEG_X = 110  # margem de segurança lateral (px) para o corte do feed do celular
TITULO_ESTILO = ("Style: Hook,Montserrat,66,&H00000000,&H000000FF,&H00FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,3,9,0,7,0,0,0,1\n"
                 "Style: Barra,Arial,10,&H001A1AE6,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n"
                 "Style: Fio,Arial,10,&H00000000,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1\n")


PALAVRAS_FRACAS = {"A", "O", "AS", "OS", "UM", "UMA", "DE", "DO", "DA", "DOS", "DAS", "NO", "NA", "NOS", "NAS", "EM", "E", "OU", "QUE",
                   "COM", "POR", "PRA", "PARA", "AO", "AOS", "SE", "MAS", "SEU", "SUA", "SEUS", "SUAS", "NUM", "NUMA", "PELO", "PELA", "ATÉ", "É", "SÓ", "MAIS"}


def quebrar_titulo(texto, larg=22):
    """Quebra a manchete em linhas LEGÍVEIS (o texto quebrava no lugar errado).
    Programação dinâmica: linhas equilibradas, preferindo quebrar depois de pontuação (: , . ! ?) e NUNCA terminando a linha
    em palavra fraca (o, a, de, do, no, e, que, com, pra...), que deve ir junto da palavra seguinte."""
    # Mede a largura REAL em pixels (Montserrat Bold 66; o libass renderiza ~0,74 do tamanho de em do PIL) e usa a faixa segura inteira:
    # "evite tantas quebras de linha, chegue perto do limite da direita" (texto de SEG_X+22 até ~975 px).
    from PIL import ImageFont
    fonte = ImageFont.truetype(os.path.join(FONTES, "Montserrat-Bold.ttf"), 66)
    px = lambda t: fonte.getlength(t) * 0.74
    LIM = 855  # largura útil do texto: de x=132 até ~996 px (o feed corta só ~3% de cada lado; ordem 23/11: usar a largura toda)
    texto = texto.replace("GTA 6", "GTA 6")  # 'GTA 6' nunca separa
    pal = texto.split(" ")
    n = len(pal)
    INF = 10 ** 9
    melhor = [INF] * (n + 1)
    prox = [0] * (n + 1)
    melhor[n] = 0
    for i in range(n - 1, -1, -1):
        for j in range(i + 1, n + 1):
            linha = " ".join(pal[i:j])
            w = px(linha.replace(" ", " "))
            if w > LIM and j > i + 1:
                break
            ult = pal[j - 1]
            folga = (LIM - w) / 25.0
            custo = folga ** 2 if j < n else folga ** 2 * 0.3
            if w < 260:
                custo += 300  # linha curtinha demais (palavra órfã, no começo ou no fim)
            if j < n:
                if ult.strip('",.:;!?').upper() in PALAVRAS_FRACAS:
                    custo += 5000  # 30/11/2026: 220 perdia para o custo de linha extra (linhas terminavam em DO/QUE/O)
                if ult[-1] in ":;,.!?":
                    custo -= 20
            custo += 450  # cada linha extra custa bastante: prefere MENOS linhas, bem preenchidas
            if melhor[j] + custo < melhor[i]:
                melhor[i] = melhor[j] + custo
                prox[i] = j
    linhas, i = [], 0
    while i < n:
        linhas.append(" ".join(pal[i:prox[i]]).replace(" ", " "))
        i = prox[i]
    return linhas


def titulo_eventos(texto, y_centro, fim=TITULO_SEG, larg=27):
    """Manchete IGUAL à referência do usuário (22/11/2026, "DEPOIS DE 15H JOGANDO / O MAGO PRESENCIOU / A CENA MAIS LINDA DA SUA VIDA"):
    MAIÚSCULAS em Montserrat Bold preta; cada linha numa caixa branca própria, caixas encostadas, borda direita irregular;
    barra vermelha (60 px) atrás das caixas, saindo 22 px acima e abaixo; fio preto fino saindo da 1ª linha até a borda direita.
    Fica no MEIO da tela só os primeiros TITULO_SEG segundos e some com fade de 0,3 s."""
    # ZONA SEGURA ("o título está fora de enquadramento no feed"): o feed do celular corta ~5% de cada lado do 9:16,
    # então tudo (barra, caixas, fio) fica entre SEG_X e 1080-SEG_X. larg=22 caracteres por linha cabe nessa faixa.
    larg = min(larg, 22)
    linhas = quebrar_titulo(texto.upper(), larg)
    passo = 83  # altura de cada caixa: linhas encostadas, sem vão
    topo = int(y_centro - passo * len(linhas) / 2)
    f = "\\fad(0,300)"
    ev = [f"Dialogue: 2,{t_ass(0)},{t_ass(fim)},Hook,,0,0,0,,{{{f}\\pos({SEG_X + 22},{topo + i * passo})}}{l}" for i, l in enumerate(linhas)]
    alt = passo * len(linhas) + 44
    ev.append(f"Dialogue: 1,{t_ass(0)},{t_ass(fim)},Barra,,0,0,0,,{{{f}\\pos({SEG_X},{topo - 22})\\p1}}m 0 0 l 60 0 60 {alt} 0 {alt}{{\\p0}}")
    ev.append(f"Dialogue: 1,{t_ass(0)},{t_ass(fim)},Fio,,0,0,0,,{{{f}\\pos({SEG_X + 60},{topo + 4})\\p1}}m 0 0 l {1000 - (SEG_X + 60)} 0 {1000 - (SEG_X + 60)} 5 0 5{{\\p0}}")
    return ev


def sub_filtro(nome_ass, cwd):
    """subtitles=... com a pasta de fontes do projeto (caminho relativo: o filtro do ffmpeg não aceita 'C:')."""
    rel = os.path.relpath(FONTES, cwd).replace("\\", "/")
    return f"subtitles={nome_ass}:fontsdir={rel}"


def ass(path_ass, palavras, ini, hook, empilhado=True):
    """Layout empilhado (padrao desde 20/11/2026): titulo fixo em caixa preta no meio, legenda em caixa escura, frase normal."""
    # legenda amarela com contorno ("use essa legenda para todos os vídeos")
    # MarginV 540 (era 170): base da legenda em y=1380; abaixo disso o TikTok/Shorts cobre com nome e descrição
    cap = f"Style: Cap,{LEGENDA_ESTILO},2,{SEG_X},{SEG_X},{LEG_MARGEM_BAIXO},1\n"
    if not empilhado:
        cap = "Style: Cap,Arial Black,84,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,2,2,60,60,520,1\n"
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
           "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           + cap
           + TITULO_ESTILO + "\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = []
    fim_total = (palavras[-1]["e"] - ini + 0.5) if palavras else 40
    if hook:  # empilhado: título na junção rosto/jogo (y=700)
        ev += titulo_eventos(hook, 700 if empilhado else 960, min(TITULO_SEG, fim_total))
    rel = [dict(w=p["w"], s=max(p["s"] - ini, 0), e=p["e"] - ini) for p in palavras]
    for a, b, txt in grupos_legenda(rel):
        ev.append(f"Dialogue: 0,{t_ass(a)},{t_ass(b)},Cap,,0,0,0,," + (txt if empilhado else txt.upper()))
    open(path_ass, "w", encoding="utf-8").write(cab + "\n".join(ev) + "\n")


def cortar(path, pick, hook, out, lang, modelo, ate, cam=None):
    d = os.path.dirname(os.path.abspath(path))
    c = next(e for e in json.load(open(os.path.join(d, "candidatos.json"), encoding="utf-8")) if e["n"] == pick)
    ini, fim = c["ini"], (ate if ate else c["fim"])
    pal = palavras_janela(path, ini, fim, lang, modelo)
    pal = [p for p in pal if p["s"] < fim]
    muds = [(max(p["s"] - ini - 0.06, 0), p["e"] - ini + 0.06) for p in pal if cens(p["w"]) != p["w"]]  # silencia palavrões no áudio
    pal = [dict(w=cens(p["w"]), s=p["s"], e=min(p["e"], fim)) for p in pal]
    os.makedirs(out, exist_ok=True)
    nome = f"clip_{pick}"
    ass(os.path.join(out, nome + ".ass"), pal, ini, hook, empilhado=bool(cam))
    dur = fim - ini
    if cam:  # layout empilhado: facecam em cima (700 px), gameplay embaixo (1000 px), faixa preta de 220 px
        cx, cy, cw, ch = cam
        vf = (f"[0:v]split=2[a][b];[a]crop=iw*{cw}:ih*{ch}:iw*{cx}:ih*{cy},scale=1080:700:force_original_aspect_ratio=increase,crop=1080:700[cam];"
              "[b]crop=ih*1.08:ih,scale=1080:1000[game];[cam][game]vstack=inputs=2,pad=1080:1920:0:0:black," + sub_filtro(nome + ".ass", out) + ","
              f"fade=t=out:st={dur - 0.4:.2f}:d=0.4[v]")
    else:
        vf = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:6[bg];"
              "[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2," + sub_filtro(nome + ".ass", out) + ","
              f"fade=t=out:st={dur - 0.4:.2f}:d=0.4[v]")
    mudo = "".join(f"volume=enable='between(t,{a:.2f},{b:.2f})':volume=0," for a, b in muds)
    af = mudo + f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={dur - 0.4:.2f}:d=0.4"
    sh(["ffmpeg", "-y", "-v", "error", "-ss", str(ini), "-i", os.path.abspath(path), "-t", f"{dur:.2f}", "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a:0", "-af", af, "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "1700k", "-bufsize", "3400k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", nome + ".mp4"], cwd=out)
    print("ok", os.path.join(out, nome + ".mp4"), f"{dur:.1f}s")
    print("LEGENDA:", " | ".join(f"{t_ass(max(p['s'] - ini, 0))} {p['w']}" for p in pal))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("momentos"); a.add_argument("video"); a.add_argument("--top", type=int, default=6); a.add_argument("--lang", default="pt")
    b = sp.add_parser("cortar"); b.add_argument("video"); b.add_argument("--pick", type=int, required=True); b.add_argument("--hook", default="")
    b.add_argument("--out", default="out"); b.add_argument("--lang", default="pt"); b.add_argument("--modelo", default="medium")
    b.add_argument("--ate", type=float, default=None, help="fim do corte em segundos do vídeo original")
    b.add_argument("--cam", default=None, help="facecam x,y,w,h em fração do quadro (ex: 0.82,0.51,0.18,0.21); liga o layout empilhado")
    r = ap.parse_args()
    if r.cmd == "momentos":
        momentos(r.video, r.top, r.lang)
    else:
        cortar(r.video, r.pick, r.hook, r.out, r.lang, r.modelo, r.ate, [float(x) for x in r.cam.split(',')] if r.cam else None)
