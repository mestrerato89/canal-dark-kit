# Processo completo: da pesquisa à publicação

## 1. Pesquisa de nicho
- Rodar os scripts da skill (`~/.claude/skills/youtube-canal-automatizado/scripts/`) com a YouTube Data API. Eles buscam vídeos fora da curva em canais pequenos e novos (método do CamtoIke). A cota diária é de 10.000 unidades, e cada busca gasta 100.
- Evitar público infantil e temas de saúde, finanças ou direito. Cada canal precisa de um formato próprio, por causa da política do YouTube de julho de 2026 sobre conteúdo inautêntico.

## 2. Bíblia e roteiro
- Bíblia do canal: formato, voz, assinaturas visuais e lista de temas.
- **Antes do roteiro: decompor a estrutura de 3 a 5 vídeos fora da curva do nicho.**
  - Transcreva com `yt-dlp --skip-download --write-auto-subs`.
  - Registre em `estrutura-<tema>.md`: os primeiros 15 s, o segundo em que a pergunta do título aparece (antes de 1 min), as viradas, os re-hooks e o fecho.
  - Copie só a estrutura que se repete entre os vídeos.
- **Fecho espelhado:** o final retoma uma imagem ou frase da abertura com o sentido mudado.
- Roteiro em etapas: estrutura, depois texto (~1.600–1.900 palavras para ~10 min), depois **checagem de fatos** com uma tabela de status, com aprovação humana. **Portão: a checagem de fatos fecha 100% ANTES de gerar qualquer voz, imagem, clipe, thumbnail ou vídeo** (regra do usuário, 04/11).

## 3. Imagens e clipes (Google Flow, conta do usuário)
- Operar o Flow pelo Chrome do usuário (Claude in Chrome).
- Imagens: Nano Banana 2.1 (0 crédito). Vídeo: Omni 1.1 Flash em 720p, 4 s, a partir da imagem (modo Frames).
- Baixar em 1K/720p. Prompts e revisão de cada imagem: ver `prompts-pompeia-flow.md` e `revisao-imagens-pompeia.md`.

- **Grade de chão:** antes de pôr um personagem ou objeto sobre uma imagem, gere a cópia com grade numerada, meça o chão e anote `chao=` e `escala=` no roteiro de edição. Assim nada flutua nem fica fora de escala.

## 4. Recursos de edição
- **Pinterest:** salvar na pasta pública `recurso-reels` e baixar com:
  `C:\estudio-criativos\venv\Scripts\gallery-dl.exe -D <pasta> --filename "{id}.{extension}" <URL_DA_SUA_PASTA_DO_PINTEREST>`
- **Fundo dos objetos:** muitos "PNG" vêm com o xadrez de transparência gravado na imagem. Recortar com `C:\estudio-criativos\venv\Scripts\rembg.exe i entrada.png saida.png`.
- **Aviso:** imagens do Pinterest pertencem a quem publicou. Servem como base de teste. Para vídeo monetizado, prefira objetos gerados no Flow ou de bancos livres.
- **Áudio:**
  - Pixabay: a API pública **não tem áudio**, só imagens e vídeos. O download é feito pelo site no Chrome, sem login, clicando no ícone de download. As trilhas funcionaram; os efeitos sonoros não baixaram dessa forma.
  - Efeitos CC0 pelo media-use: `npx hyperframes media-use resolve --type sfx --intent "..." --project .`.
  - As músicas do HeyGen exigem a CLI `heygen`, que não roda no Windows (só pelo WSL).

## 5. Voz e tempos
- `Canal-Dark\_base\ferramentas\` (defina antes `EPISODIO=<pasta do episódio>`; ver `LEIA-ME.txt`):
  - `prep_narration.py`;
  - `tts_kokoro.py [voz] [vel]`: **voz do canal = Kokoro `am_michael`** (escolhida em 04/11); números por extenso só na fala; rode com `python -E -P`;
  - `build_audio.py`: voz, junção e tempos de cada palavra pelo Whisper;
- Antes do corte: `python -I _base\ferramentas\corrige_nomes.py [nomes extras]` acerta a grafia dos nomes próprios nas palavras do Whisper (legenda e âncoras), sem mudar os tempos (07/11). Toda correção de palavras vem antes do tighten.
- Depois: `_base\ferramentas\tighten.py 9999 <pasta do projeto longo>` corta as respirações (0,16/0,36 s). Com o Kokoro o corte é só ~9% (ele já fala com poucas pausas).
- Whisper: `C:\estudio-criativos\venv\Scripts\python.exe C:\estudio-criativos\ferramentas\transcrever.py <arquivo> en small`.
- O Whisper escreve números como algarismos ("18", "2 .8", "30 km"). As frases-âncora das cartelas precisam usar essa grafia.

## 6. Edição
Há duas ferramentas instaladas, e elas podem ser combinadas (a saída de uma vira plano da outra):
- **HyperFrames** (HTML + GSAP → vídeo). Skills: `/hyperframes`, `/hyperframes-cli`, `/hyperframes-registry` (cerca de 450 blocos prontos: transições, tipografia, glitch, grão), `/media-use`, `/reverse-any-video`, `/style-sampling`, `/remotion-to-hyperframes`, `/slideshow`, `/figma`.
  - Sempre: `npx hyperframes check --json` sem erros, depois `snapshot --at ...` e olhar os quadros antes de renderizar.
  - Problemas já vistos:
    - dois tweens no mesmo elemento de um clip longo deixaram a tela preta (use um clip curto para cada fade);
    - não anime `letterSpacing`;
    - mais de ~40 elementos com desfoque num arquivo saem pretos na captura (divida em arquivos de até 5 cartelas);
    - `<audio>` sem `data-duration` toca até o fim do vídeo.
  - Velocidade: 40 s de 1080p levam cerca de 220 s de render nesta máquina.
- **Remotion** (React → vídeo). Kit em `C:\estudio-criativos\remotion`. Skills: `remotion-best-practices` e as demais `remotion-*`, mais `criativo-video`.
- **Three.js (3D):** roda dentro do HyperFrames. Use só como assinatura (câmera sobre o mapa ou o relevo, 1 a 2 vezes por vídeo). O molde `mapa-3d` ainda não existe.
- **Mixagem final:** `ffmpeg -i bruto.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k final.mp4`.

## 7. Portão humano e publicação
- O usuário assiste e aprova antes de publicar. Marcar como conteúdo sintético (IA) no YouTube.
- Thumbnail (3 variações), título, descrição com fontes e créditos (incluindo os efeitos CC BY, se houver).
- Upload agendado pela YouTube Data API (OAuth, `videos.insert`). Isso ainda não foi configurado.

## 8. Análise semanal
CTR → retenção → visualizações por inscrito. Ajustar o próximo roteiro a partir disso.

## Vídeo longo horizontal (16:9), gerado automaticamente (04/11)
- Projeto do episódio: `canais\<canal>\episodios\epNN-<tema>\producao\longo\`. Modelo: o do EP01 (`canais\meu-canal-documentario\episodios\ep01-pompeia\producao\longo\tools\build_longo2.py` e `roteiro_edicao.py`).
- Passos:
  1. `tighten.py 9999 <pasta>` gera a voz cortada e `words-cut.json`; copie os dois para `longo\assets\audio` e `longo\tools`.
  2. `python -I tools/build_longo2.py` monta o vídeo a partir do roteiro de edição.
  3. `npx hyperframes check --json`, depois `snapshot --at ...` para conferir quadros e, por fim, `render`.
  4. Por fim: `ffmpeg -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11`.
- Como funciona: a narração é cortada em blocos de cerca de 2 s (frases e vírgulas). Cada bloco recebe um molde do reel, sem repetir o anterior:
  - estúdio com cartão de foto;
  - foto cheia com etiqueta amarela digitando;
  - fundo chapado com objeto ou personagem na frente do texto 3D;
  - tela preta com palavra laranja (com pedras caindo nas seções 4 e 5);
  - papel rasgado com tinta;
  - faixas diagonais;
  - caderno sobre quadriculado;
  - clipe do Flow na primeira vez que a cena dele aparece.
- Cartelas fixas: os capítulos do relógio ("T–18:00" etc.) e as especiais presas a frases do roteiro (`SPECIAL`): número contando, anel de %, palavra riscada, A/B, citação e data.
- Tamanho do texto: `fit()` escolhe a maior fonte que cabe na caixa (largura × altura). A primeira versão usava no máximo 3 linhas, e o texto ficava pequeno demais.
- Trilha: `musica-longa.mp3` é a música do Pixabay emendada 5 vezes com crossfade de 4 s, no volume 0,08.
- Para um novo episódio, troque `SCENES` (imagens por seção), `CHAPTER`, `SPECIAL`, `KEYW` e `OBJ`.

## Vídeo longo v2: roteiro de edição como fonte única (04/11)
O v1, com 8 moldes girando em ciclo e 26 imagens para 224 cenas, foi reprovado: "elementos repetitivos, previsível, não gruda visualmente". O usuário pediu duas coisas:
1. adaptar ao nicho, ao estilo e ao roteiro (as referências dão ritmo e movimento, não os objetos);
2. deixar tudo detalhado no roteiro, para a edição não fugir dele.

**Passo a passo:**
1. Escreva `roteiro-edicao-<episodio>.md`, com uma linha por cena: frase-âncora da fala, molde, parâmetros, texto na tela, transição e som. Inclua a lista de recursos com os prompts do Flow. Modelo: `roteiro-edicao-pompeia.md`.
2. Valide o roteiro antes de gerar qualquer coisa: `python -I tools/roteiro_edicao.py`.
   - Toda âncora precisa ser encontrada na ordem da fala.
   - Molde, transição e som precisam existir no vocabulário.
   - O script avisa quando a variedade é quebrada: mesmo molde seguido ou mais de 2 vezes em 6 cenas, imagem repetida com menos de 8 cenas de distância, mesma transição seguida.
   - Corrija o roteiro até ficar com 0 avisos.
3. Gere os recursos no Flow com os prompts do roteiro, escolha uma opção de cada e recorte personagens e objetos com rembg.
4. Monte: `python -I tools/build_longo2.py 90` para o teste e, sem argumento, para o vídeo inteiro. O script grava `tools/relatorio-edicao.txt` com cena, tempo, âncora, molde, transição, som e texto, para conferir contra o roteiro.
5. Rode `npx hyperframes check --json` (meta: 0 erros e 0 avisos de lint/runtime), depois `snapshot --at` em pontos de cada molde novo e, por fim, `render`. Termine com `loudnorm`.

**Regras técnicas aprendidas no v2:**
- Não animar `letterSpacing`.
- A transição anima o invólucro `#<cena>-tr` e o empurrão de câmera anima `#<cena>-cam`, nunca os dois no mesmo elemento.
- Texto fixo com várias linhas: cada linha precisa caber inteira na largura, senão invade a de baixo.
- Não usar `transform` no CSS de algo que o GSAP vai escalar (use `tl.set`).
- A duração da voz é a do próprio arquivo `.wav`.

## Shorts a partir do vídeo longo (06/11)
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
