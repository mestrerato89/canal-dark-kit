# Estilo de edição escolhido pelo usuário (3 vídeos de referência)

Links: https://es.pinterest.com/pin/1086986060083566595/ (Costco / reciprocidade, a principal) ·
https://es.pinterest.com/pin/1086986060093080346/ (Stripe / OpenRouter) ·
https://es.pinterest.com/pin/1086986060082670976/ (cérebro / marketing).

Os arquivos baixados, as partes cortadas por cena e as folhas de quadros estão em `C:\estudio-criativos\referencias\`. Cópias das folhas estão em `<PASTA_DO_PROJETO>\referencias\`.

## Por que isto importa
A primeira versão em HyperFrames (só cartelas de texto chapadas e fotos com zoom) foi reprovada: "não ficou bom, preciso de algo mais dinâmico, use mais motion". O que segura a atenção nas referências é que **algo muda a cada 1–2 s e cada ideia ganha um objeto físico**, não só uma palavra.

## O que medir antes de copiar
Gere tiras a 5 quadros/s de trechos de 6 s:

```
ffmpeg -ss 0 -t 6 -i ref.mp4 -vf "fps=5,scale=180:-2,tile=10x3" tira.png
```

E divida em cenas:

```
scenedetect -i ref.mp4 -o partes detect-adaptive split-video -c
```

Ritmo medido: o Costco tem cenas de 0,7–3,8 s (mediana ~2 s) e o Stripe de 0,7–2,7 s (mediana ~1 s).

## A gramática
1. **Texto na fala, palavra por palavra.** Fonte condensada, pesada, em caixa alta (Archivo Black, League Gothic). A palavra-chave entra 2–3× maior, em cor (vermelho #d7261e ou âmbar #ffb000), com escala vindo de grande para o tamanho final e desfoque saindo.
2. **Um objeto recortado por ideia, interagindo com o texto.** A mão com a bandeja tampa as letras; a palavra fica atrás do objeto (texto atrás do vulcão); a mão aponta para a palavra; o objeto cai com quique.
3. **Fotos como cartões.** Borda branca grossa, sombra, inclinação 3D (rotationY e rotationZ), entrando de cima. Por baixo, papel antigo, papel quadriculado ou cor chapada com grão. Foto em tela cheia só com panorâmica lateral (mostra a largura da imagem 16:9 num quadro 9:16).
4. **A câmera nunca para.** Soco de zoom de 1,1 para 1 no corte, empurrão contínuo, tremor nas cenas de impacto (pedras, desabamento).
5. **Transições com causa.** Mancha de tinta vermelha que cresce e vira o fundo; barras de glitch RGB; flash branco; chicote com faixa de luz; zoom com desfoque. Varie: nunca a mesma em duas costuras seguidas.
6. **Ênfase gráfica.** Caixa de seleção com cantos em volta da palavra (Stripe), janela de diálogo com texto digitando, número contando ou com anel de progresso, seta desenhada à mão se revelando (clip-path).
7. **Som.** Trilha escura entrando no trecho forte (não no começo calmo); efeitos só no que acontece na tela: impacto no número, pedras na queda, whoosh no chicote, clique nas palavras-chave.

## Implementação
Gerador do teste de 40 s (projeto já na Lixeira; o estilo vive no `build_short.py`), com 13 cenas, uma composição por cena, mais `fx.html` para as transições. Reutilize as funções `words_block`, `cam` e `scene`.

## Atualização 03/11 (v2, aprovada para teste)
- **Narração sem respirações:** `reel-teste\tools\tighten.py <até_s>` corta cada vão para no máximo **0,16 s** entre palavras e **0,36 s** depois de pontuação, com fade de 20 ms. Os valores foram ajustados com o usuário: 0,06/0,14 ficou justo demais e 0,12/0,28 ainda pediu "só mais um pouquinho". Gera `voz-cortada.wav` e `words-cut.json`. A narração fica ~25% mais curta.
- **O usuário escolheu a referência do Costco** como base única de motion e edição: `reel-teste\tools\build2.py` (22 cenas, 1,9 s em média). Peças: estúdio cinza com foto P&B, letra 3D vermelha ou creme, objeto na frente do texto, grade de letras, faixas diagonais, caderno sobre quadriculado verde-água, anel de progresso, etiqueta amarela digitando, sismógrafo se desenhando, tela preta com palavra laranja.
- **Recursos:** usar os pins do Pinterest sem receio (autorização do usuário). Já recortados em `<PASTA_DO_PROJETO>\recursos\` (ver `RECURSOS.md`).

## Sincronia (04/11, voz Kokoro)
- Palavra na tela entra 0,03 s antes do tempo do Whisper, e o corte de cena 0,08 s antes. Com uma voz de ataque suave (Kokoro), o usuário sentiu o vídeo "à frente do áudio". Correção: `SYNC = 0.15` em build2.py (a voz começa 0,15 s antes). **Aprovado pelo usuário na v6.** Se mudar a voz, teste de novo de ouvido.
- O Whisper parte números ("2" + ",000"), o que desloca os índices das palavras: `build_audio.py` junta esses pedaços.
- Depois do render: `ffmpeg -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11` (o HyperFrames entrega em ~-17 LUFS).

## Shorts a partir do vídeo longo (Pompeia, 06/11/2026)
- **Fonte única:** `roteiro-shorts-pompeia.md`. Cada Short tem uma seção `## S1 · …` com uma linha `Trecho: "início" → "fim"` e uma tabela com uma linha por cena (mesmas colunas do roteiro de edição do longo).
- **Gerador:** `canais\meu-canal-documentario\episodios\ep01-pompeia\producao\shorts\tools\build_short.py S1`. Ele:
  - acha as âncoras nas palavras do Whisper do longo;
  - corta o trecho da voz;
  - copia só os recursos usados;
  - avisa quando a variedade é quebrada;
  - grava `tools\relatorio-S1.txt`.

  Depois rode `npx hyperframes check --json`, `snapshot` e `render`, e termine com `loudnorm`.
- **Moldes verticais:** `foto`, `estudio`, `objeto`, `preto`, `clipe`, `numero`, `carta` e `fim`, mais os parâmetros `topo=` (faixa de contexto no gancho) e `chave=`.
- **Como escolher o trecho:**
  - comece por uma frase que se sustenta sozinha;
  - termine numa pergunta ou num fato forte;
  - fique entre 30 e 55 s;
  - deixe de fora os trechos de morte (respeito);
  - o último quadro chama para o vídeo completo.
- **Problemas já vistos:**
  - no ffmpeg, `-ss`/`-to` vêm ANTES de `-i` quando há `afade`; com o corte depois de `-i`, o fade cai no tempo do arquivo original e a voz sai muda (o check acusa `audio_clip_silent`);
  - âncora com `%` não casa, porque o Whisper separa o `%` numa palavra vazia: use só as palavras antes dele;
  - o número gigante precisa caber na largura de 1080 px, senão quebra a linha e invade o rótulo.
