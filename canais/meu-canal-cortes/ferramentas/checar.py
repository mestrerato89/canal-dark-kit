r"""Porta automática antes de postar (no lugar da aprovação manual). Saída 0 = pode postar; 1 = NÃO posta.
  python checar.py <clip.mp4> --criador "Nome do canal" --legenda "texto da postagem"
Lê ..\bloqueados.txt e ..\cortes\fontes.csv. Regras: ..\REGRAS-CORTES.md
"""
import argparse, csv, json, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
PROIBIDAS = ["vazou", "vazamento", "leak", "baixar de graça", "download grátis", "jogue antes", "play early", "crack", "pirata", "glitch de dinheiro", "money glitch"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("--criador", required=True); ap.add_argument("--legenda", required=True)
    a = ap.parse_args()
    res = []

    def chk(nome, ok, det=""):
        res.append((nome, ok, det))

    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-show_entries", "format=duration",
                        "-of", "json", a.clip], capture_output=True, text=True)
    info = json.loads(p.stdout or "{}")
    dur = float(info.get("format", {}).get("duration", 0))
    tipos = [s.get("codec_type") for s in info.get("streams", [])]
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    dinamico = "dinamico" in os.path.basename(a.clip).lower()  # dinamico.py: use --nome dinamico_<algo>
    lim = 65 if dinamico else 45  # formato dinâmico (opinião+gameplay) vai até 65 s
    chk(f"duração 7–{lim} s", 7 <= dur <= lim, f"{dur:.1f}s")
    chk("1080x1920", (v.get("width"), v.get("height")) == (1080, 1920), f"{v.get('width')}x{v.get('height')}")
    chk("tem áudio", "audio" in tipos)
    bloq = [l.strip().lower() for l in open(os.path.join(RAIZ, "bloqueados.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]
    chk("criador não está bloqueado", a.criador.lower() not in bloq)
    fonte = False
    fp = os.path.join(RAIZ, "cortes", "fontes.csv")
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp, encoding="utf-8")):
            if r.get("criador", "").lower() == a.criador.lower() and r.get("link_do_momento") and r.get("tipo_permissao"):
                fonte = True
    chk("fonte registrada em fontes.csv (link do momento + permissão)", fonte)
    chk("crédito na legenda", "corte de" in a.legenda.lower() and a.criador.lower() in a.legenda.lower())
    achou = [w for w in PROIBIDAS if w in a.legenda.lower()]
    chk("sem palavras proibidas", not achou, ", ".join(achou))
    ass = os.path.splitext(a.clip)[0] + ".ass"
    chk("gancho nos 2 primeiros segundos", os.path.exists(ass) and "Hook," in open(ass, encoding="utf-8").read())

    ok = all(r[1] for r in res)
    for n, o, d in res:
        print(("PASS " if o else "FAIL ") + n + (f"  [{d}]" if d else ""))
    print("=> PODE POSTAR" if ok else "=> NÃO POSTA (corrigir e rodar de novo)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
