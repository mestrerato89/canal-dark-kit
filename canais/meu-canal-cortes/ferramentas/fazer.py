r"""Faz UM corte pronto da fila: render + metadados + fontes.csv + checar.
  python fazer.py --fila <fila.json> --janelas <pasta_janelas> --janela N --pick K --hook "gancho" --titulo "Título #Shorts"
Saída: cortes/fila/prontos/<fonteid>_<janela>_<pick>/ (clip_K.mp4, clip_K.ass, meta.json)
O tempo absoluto no vídeo original sai de: início da janela (pico - 30 s) + início do trecho achado por cortar.py momentos.
"""
import argparse, csv, json, os, subprocess, sys
from datetime import date

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PY = os.environ.get("PY_ESTUDIO", r"C:\estudio-criativos\venv\Scripts\python.exe")
PERM = "sem permissao previa (risco assumido pelo dono do canal)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fila", required=True); ap.add_argument("--janelas", required=True)
    ap.add_argument("--janela", type=int, required=True); ap.add_argument("--pick", type=int, default=1)
    ap.add_argument("--hook", required=True); ap.add_argument("--titulo", required=True); ap.add_argument("--ate", type=float, default=None); ap.add_argument("--cam", default=None)
    a = ap.parse_args()
    fila = json.load(open(a.fila, encoding="utf-8"))
    f = fila["fonte"]
    c = next(x for x in fila["candidatos"] if x["n"] == a.janela)
    base = max(c["pico"] - 30, 0)
    seg = os.path.join(a.janelas, str(a.janela), "seg.mp4")
    cand = json.load(open(os.path.join(os.path.dirname(seg), "candidatos.json"), encoding="utf-8"))
    pk = next(x for x in cand if x["n"] == a.pick)
    abs_ini = int(base + pk["ini"])
    out = os.path.join(RAIZ, "cortes", "fila", "prontos", f"{f['id']}_{a.janela}_{a.pick}")
    cmd = [PY, "-I", os.path.join(AQUI, "cortar.py"), "cortar", seg, "--pick", str(a.pick), "--hook", a.hook, "--out", out, "--modelo", "medium"]
    if a.ate:
        cmd += ["--ate", str(a.ate)]
    cams = json.load(open(os.path.join(AQUI, "cams.json"), encoding="utf-8"))
    cam = a.cam.split(",") if a.cam else cams.get(f["criador"])
    if not cam:
        sys.exit(f"sem facecam em cams.json para {f['criador']}: olhe um quadro e adicione [x,y,w,h] (fração) antes")
    cmd += ["--cam", ",".join(str(x) for x in cam)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print([l for l in r.stdout.splitlines() if l.startswith(("ok", "LEGENDA"))] or r.stderr[-300:])
    clip = os.path.join(out, f"clip_{a.pick}.mp4")
    if not os.path.exists(clip):
        sys.exit("render falhou")
    link = f"https://www.youtube.com/watch?v={f['id']}&t={abs_ini}s"
    legenda = f"Corte de {f['criador']}"  # sem link
    meta = dict(fonte=f["id"], criador=f["criador"], canal=f["canal"], janela=a.janela, tempo_s=abs_ini, link=link, hook=a.hook,
                titulo=a.titulo, legenda=legenda, arquivo=clip, estado="pronto", youtube_id="", agendado_para="")
    json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    fp = os.path.join(RAIZ, "cortes", "fontes.csv")
    with open(fp, "a", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow([date.today().isoformat(), f["criador"], f["canal"], link, PERM, "", "", date.today().isoformat()])
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(AQUI, "checar.py"), clip, "--criador", f["criador"], "--legenda", legenda],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout.strip().splitlines()[-1], "|", clip)


if __name__ == "__main__":
    main()
