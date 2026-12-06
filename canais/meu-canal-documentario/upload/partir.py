"""Parte um vídeo em pedaços de 9 MB para o envio pelo YouTube Studio no Chrome.

A ferramenta file_upload do Claude in Chrome aceita no máximo 10 MB por chamada,
por isso o vídeo vai em pedaços e é remontado na página (MANUAL, seção 2).

Uso: python partir.py <video.mp4> <pasta_de_saida>
Saída: p000.bin, p001.bin, ... e o SHA-256 do original (para conferir a remontagem).
"""
import hashlib
import os
import sys

PEDACO = 9 * 1024 * 1024


def main():
    video, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    for f in os.listdir(saida):
        if f.endswith(".bin"):
            os.remove(os.path.join(saida, f))
    h = hashlib.sha256()
    n = 0
    with open(video, "rb") as src:
        while True:
            bloco = src.read(PEDACO)
            if not bloco:
                break
            h.update(bloco)
            with open(os.path.join(saida, f"p{n:03d}.bin"), "wb") as dst:
                dst.write(bloco)
            n += 1
    print(f"partes {n} tamanho {os.path.getsize(video)} hash-inicio {h.hexdigest()[:12]}")


if __name__ == "__main__":
    main()
