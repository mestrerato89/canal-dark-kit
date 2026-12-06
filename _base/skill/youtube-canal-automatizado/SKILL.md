---
name: youtube-canal-automatizado
description: Operação de canais de YouTube (vídeos longos + Shorts) com produção automatizada e portão humano — pesquisa de nicho por outliers com a YouTube Data API, bíblia do canal, roteiro em etapas com checagem de fatos, voz, legendas com Whisper, imagens no Google Flow, montagem em Remotion/FFmpeg, thumbnail, upload agendado e ciclo semanal de analytics. Inclui dependências, links do GitHub, custos e regras da política do YouTube 2026. Use sempre que o usuário falar de canal do YouTube, canal faceless, vídeo automatizado, pesquisa de nicho, bíblia do canal, roteiro de vídeo, "último dia", Pompeia, pipeline de vídeo, Remotion, Google Flow, Whisper, upload no YouTube, Shorts, retenção, CTR ou monetização — mesmo que ele não diga o nome da skill.
---

# YouTube: canais automatizados com portão humano

Esta skill descreve **todo o processo** combinado com o usuário (Brasil, português) para criar canais de YouTube
com produção automatizada, **sem parecer genérico** e **dentro da política de monetização de 2026**.
Leia `references/relatorio-pesquisa.md` para o raciocínio por trás de cada decisão.

## 0. Princípios (valem sempre)

1. **Automatize a produção, não a decisão.** O usuário aprova nicho, bíblia, roteiro e **cada vídeo** (5–10 min) antes de publicar.
2. **Política do YouTube (julho/2026):** não monetiza conteúdo (1) genérico/repetitivo/de template, (2) "off-putting"/manipulativo/chocante, (3) persona de IA falando de saúde, finanças ou jurídico. Por isso: formato próprio por canal, tom respeitoso, sem cenas gráficas, sem esses nichos.
3. **Nunca copiar canal alheio** (estrutura, título, thumbnail). Decodifique padrões de **8–10 canais**, não de um só.
4. **Sem pessoas reais reconhecíveis** nas imagens; sem diálogo inventado apresentado como fato; reconstruções marcadas como tais.
5. **Sem fraude de engajamento** (compra de likes, bots, comentários falsos, contas em massa).
6. **Nunca driblar filtros** de ferramentas de IA (ex.: trocar nomes para o Flow aceitar). Reescreva o prompt de forma legítima.
7. **Chaves e senhas nunca no chat nem no git.** Ficam em `<PASTA_DO_PROJETO>\\_base\\chaves\`. Ao ler arquivo de chave, não imprimir.
8. **Confirmar antes de gastar créditos** (Flow, ElevenLabs, APIs pagas) e antes de publicar.
9. **Marcar conteúdo sintético** realista no upload e **creditar música/fontes**.
10. **Checagem de fatos antes de gerar qualquer coisa** (voz, imagem, vídeo, thumbnail). Ver Fase 3, passo 4.
11. **Não prometer receita.** Monetização leva meses; a maioria dos canais não chega lá cedo.

## 1. Estado atual do projeto

**Memória do projeto (ler primeiro ao retomar):** `<PASTA_DO_PROJETO>\LEIA-PRIMEIRO.md`, `PROCESSO.md` e `FERRAMENTAS-E-SKILLS.md`. O estado mais recente está nesses arquivos; atualize-os a cada marco.

- Canal 1: **"O último dia" (inglês)**, formato "The Last N Hours of…". Nome ainda a validar.
- Piloto "The Last 18 Hours of Pompeii":
  - roteiro, 26 imagens e 6 clipes do Flow prontos;
  - **voz final: Kokoro `am_michael` (escolhida em 04/11)**, local e grátis. `scripts\tts_kokoro.py` narra sections.json (números por extenso só na fala) e grava sec-XX.wav; depois `build_audio.py` (PYTHONPATH=%TEMP%\fw) e `tighten.py 9999 <pasta>`. Rode o Python com `-E -P` (o Kokoro está no site-packages do usuário). Amostras e cópia dos scripts em `voz\`;
  - checagem de fatos parcial.
- Edições feitas:
  - Remotion v2 (cortes de 3 s) aprovada como base técnica;
  - **HyperFrames v1 reprovada pelo usuário**: só cartelas de texto chapadas, sem objetos e com pouco movimento.
  - O próximo passo é o teste de 40 s no **estilo das 3 referências** (`references/estilo-reels.md`).
- Recursos: uma pasta pública sua do Pinterest (opcional), baixada e recortada em `C:\estudio-criativos\recursos\`. Trilha do Pixabay em `recursos\audio-pixabay`.
- Chave da YouTube Data API em `<PASTA_DO_PROJETO>\\_base\\chaves\youtube.txt` (o arquivo tem o rótulo "Key:"; os scripts o removem).

## 2. Dependências

### 2.1 Já instalado na máquina do usuário (verificado em 02/11/2026)
Node.js v24, Python 3.12, FFmpeg 8.1, Git 2.53, yt-dlp, Claude Code (app desktop), Chrome com a extensão Claude in Chrome.

### 2.2 Software e repositórios (links do GitHub)

| Ferramenta | Para quê | Instalar | Licença / observação |
|---|---|---|---|
| **Claude Code** | Orquestra tudo | App desktop já instalado | Plano do usuário |
| **FFmpeg** | Áudio/vídeo, loudness, conversão | `winget install Gyan.FFmpeg` | — |
| **Node.js 20+ / Python 3.10+ / Git** | Base | `winget install OpenJS.NodeJS`, `Python.Python.3.12`, `Git.Git` | — |
| **Remotion** — https://github.com/remotion-dev/remotion | Montagem programática (React) | `npx create-video@latest` | Grátis para pessoa física e empresas de até 3 pessoas (informação do kit do usuário; **conferir termos**); acima disso exige licença paga |
| **Remotion skills** — https://github.com/remotion-dev/skills | Boas práticas para o agente | `npx skills add remotion-dev/skills --agent claude-code --global --yes` | Licença não aparece na página |
| **OpenMontage** — https://github.com/calesthio/OpenMontage | Pipelines prontos de vídeo (documentário, explainer…) integrando vários geradores | `git clone https://github.com/calesthio/OpenMontage.git` e `make setup` | **AGPL-3.0**; opções sem chave de API (Piper, Pexels, Wikimedia, Archive, NASA); orçamento padrão US$ 10; precisa Python 3.10+, Node 18+, FFmpeg |
| **faster-whisper** — https://github.com/SYSTRAN/faster-whisper | Transcrição com tempo por palavra | `pip install faster-whisper` | MIT. **No Windows, instalar em caminho curto** (ver §8) |
| **yt-dlp** — https://github.com/yt-dlp/yt-dlp | Baixar áudio/vídeo para estudo (X/Instagram); YouTube pode exigir login | `winget install yt-dlp.yt-dlp` | Respeite direitos autorais; só para pesquisa |
| **google-api-python-client** — https://github.com/googleapis/google-api-python-client | Upload agendado e analytics (OAuth) | `pip install google-api-python-client google-auth-oauthlib` | Em modo de manutenção, estável |
| **Kokoro TTS** — https://github.com/hexgrad/kokoro | Voz local grátis (inglês, espanhol, **português do Brasil**…) | `pip install kokoro soundfile` | Apache-2.0; qualidade a testar antes de adotar |
| **backgroundremover** — https://github.com/nadermx/backgroundremover | Recortar personagens/objetos (imagem e vídeo) | `pip install backgroundremover` | Código MIT, modelos Apache-2.0; usa GPU se houver; falha em pelo/cabelo |
| **herk-edit-kit** — https://github.com/nateherkai/herk-edit-kit | Skills de edição (corte de silêncio, Shorts, cartões de motion) | Abrir a pasta no Claude Code | **Licença não declarada na página; confirmar antes de uso comercial**; Node 22+, Chrome |
| Pillow, NumPy | Imagens/áudio em scripts | `pip install pillow numpy` | — |
| **HyperFrames** — https://github.com/heygen-com/hyperframes | Edição em HTML + GSAP → vídeo, com ~450 blocos prontos e skills (`hyperframes`, `-cli`, `-registry`, `media-use`, `reverse-any-video`, `style-sampling`…) | `npx skills add heygen-com/hyperframes --all --agent claude-code --global --yes`; projeto: `npx hyperframes init <pasta>` | Login no HeyGen feito (plano Free). A CLI `heygen` (música e imagens do catálogo) **não roda no Windows** |
| **Kit "estúdio de criativos"** (do usuário) | Remotion com kit de cortes curtos, legenda com palavra-chave, efeitos sintetizados, Whisper e skill `criativo-video` | Instalado em `C:\estudio-criativos` (com venv Python) | Takes do Pinterest são de terceiros |
| **gallery-dl** — https://github.com/mikf/gallery-dl | Baixar pins e pastas do Pinterest | No venv do estúdio | Só material de referência ou base de teste |
| **rembg** — https://github.com/danielgatis/rembg | Recortar o fundo de objetos (muitos "PNG" do Pinterest vêm com o xadrez gravado na imagem) | No venv do estúdio | Primeira execução baixa ~1 GB; ~1 min por imagem na CPU |
| **PySceneDetect** — https://github.com/Breakthrough/PySceneDetect | Dividir vídeos de referência em cenas para medir o ritmo | No venv do estúdio | — |

**Só para protótipo:** MoneyPrinterTurbo — https://github.com/harry0703/MoneyPrinterTurbo (MIT; música padrão pode ter direitos autorais).
**Descartadas:** NarratoAI (narra filmes/séries de terceiros), OpenBot (licença não comercial; é orquestração de agentes, não gera vídeo), FacelessOS e TubeGen (templates pagos, clonagem de canais).

### 2.3 Contas, chaves e serviços
| Item | Uso | Onde guardar | Custo |
|---|---|---|---|
| **YouTube Data API v3** (Google Cloud) | Pesquisa de nicho e analytics | `<PASTA_DO_PROJETO>\\_base\\chaves\youtube.txt` | Grátis; cota diária padrão 10.000 unidades (busca = 100, leitura = 1) |
| **OAuth client do YouTube** (tipo "App para computador") | Upload/agendamento | `<PASTA_DO_PROJETO>\\_base\\chaves\youtube_oauth.json` | Grátis; projeto não auditado pode forçar uploads privados — confirmar no seu projeto |
| **Google Flow (plano PRO do usuário)** | Imagens ilimitadas; vídeo ≈ 12 créditos por clipe de 8 s (confirmar no Flow); 50 créditos/dia extras | Conta do usuário | Já pago |
| **ElevenLabs** (opcional) | Voz de qualidade | `<PASTA_DO_PROJETO>\\_base\\chaves\elevenlabs.txt` | US$ 5–22/mês (conferir) |
| **API do Google (Gemini/Vertex: Veo, Imagen)** | Só se automatizar a geração sem usar a interface do Flow | `<PASTA_DO_PROJETO>\\_base\\chaves\gemini.txt` | Cobrada por uso, à parte do Flow |
| **NotebookLM** (opcional) | Pesquisa e roteiro **a partir das fontes do usuário** | Conta Google | Grátis |

### 2.4 Hardware
PC Windows 10/11 com 8 GB+ RAM. GPU NVIDIA é opcional (acelera Whisper local, backgroundremover e voz local). Sem GPU tudo funciona, mais devagar.

## 3. Estrutura de pastas (vários canais, um projeto)
Tudo fica **dentro da pasta do projeto** (ex.: `<PASTA_DO_PROJETO>`), com **cada canal na sua pasta** e o que é comum em `_base\`. Nunca use uma pasta fora do projeto (regra do usuário, 04/11/2026) e nunca misture arquivos de canais diferentes (06/11/2026).
```
<projeto>\
  LEIA-PRIMEIRO.md            (índice geral + regras de organização)
  _base\                      (comum a todos os canais)
    docs\                     (PROCESSO, FERRAMENTAS-E-SKILLS, EMBALAGEM-E-RETENCAO, MANUAL-APPS-EXTERNOS, LICOES-APRENDIDAS)
    ferramentas\              (voz Kokoro, Whisper, tighten; usam a variável EPISODIO)
    recursos\                 (só recortados: elementos, personagens, pixel-art, áudio CC0)
    referencias\ estudos\ skill\
  canais\<canal>\
    LEIA-PRIMEIRO.md          (estado do canal)
    biblia-canal.md  marca\  esteira\ (ESTADO.md, PAUTA.md)  relatorios\  upload\ (script + <tema>.json + enviados.json)
    episodios\epNN-<tema>\
      roteiro-*.md, roteiro-edicao-*.md, roteiro-shorts-*.md, prompts-*-flow.md, revisao-imagens-*.md, estrutura-*.md
      producao\               (longo\, shorts\, thumbs\ = projetos HyperFrames; audio\; recursos-flow\escolhidas)
      publicado\              (só os finais: longo, Shorts, thumbnail)
```
**Limpeza obrigatória no fim de cada etapa (vai para a Lixeira, nunca apagar de vez):** originais depois de recortados (fica só o recortado), opções do Flow não escolhidas, zips e arquivos de Downloads, snapshots, renders intermediários, prévias, `sec-XX.wav`/`narration.wav` depois da voz cortada, versões reprovadas.

## 4. Fluxo completo

### Fase 1 — Pesquisa de nicho (método do @CamtoIke)
1. Rode `scripts/pesquisa_nichos.py` (busca geral; **mistura Shorts**) e `scripts/pesquisa_nichos.py medium` (**só vídeos de 4–20 min**; use este para canal de vídeo longo).
   - Critérios: canal criado há ≤ 135 dias, < 100 mil inscritos, vídeo com ≥ 100 mil views (≥ 50 mil no modo `medium`).
   - Cota: ~100 unidades por busca; 50 buscas ≈ 5.000. Planeje 2 rodadas por dia no máximo.
2. Rode `scripts/consistencia.py "Canal A" "Canal B" …` (últimos 12 uploads: mediana/média de views, longos, cadência). **Descarte canais de um vídeo só.**
3. Rode `scripts/concorrentes.py` (edite o dicionário `NICHOS`) para listar 10–14 concorrentes por nicho e avaliar saturação.
4. Regras de decisão: concorrentes grandes e antigos = saturado; pequenos, novos e consistentes = aberto; onda de clones novos no mesmo formato = alerta de template.
5. Excluir: saúde, finanças, jurídico, infantil, religião, pessoas reais, conteúdo perturbador, formatos copiáveis em massa.
6. **Limites:** a API não informa monetização nem receita. Estime RPM por faixa de nicho e deixe isso explícito.

### Fase 2 — Bíblia do canal
Arquivo `bible.md` com: conceito em 1 frase, público, nome, 2–3 formatos, estrutura com tempos, voz e regras de roteiro (frases proibidas, fatos, tom), estilo visual com assinaturas, diferenciais, 10 primeiros temas, metas do piloto. Modelo: `references/exemplo-bible-ultimo-dia.md`. **Aprovação do usuário antes de seguir.**

### Fase 3 — Pipeline por vídeo
1. **Ideia e embalagem:** escolha o tema; defina título e 3 conceitos de thumbnail **antes** do roteiro.
2. **Pesquisa:** reúna fontes primárias e secundárias em `sources.md` (NotebookLM com as fontes do usuário ajuda). Toda afirmação importante precisa de fonte.
3. **Roteiro em etapas (prompts encadeados):** ângulo → outline com tempos → seções → enxugar → "critique os 20% mais fracos". Gancho com payoff em ≤ 15 s; re-hook a cada 60–90 s; fecho com pergunta específica + gancho do próximo vídeo.
   - **Antes de escrever, decomponha a estrutura de 3 a 5 vídeos fora da curva do nicho** (os mesmos da pesquisa de outliers). Para cada um: transcreva (`yt-dlp --skip-download --write-auto-subs --sub-langs "en-orig,pt-orig" --sub-format vtt`) e peça a análise do roteiro em `estrutura-<tema>.md`:
     - o que acontece nos primeiros 15 s;
     - em que segundo a pergunta do título é feita (meta: antes de 1 min);
     - as viradas: "dá errado antes de dar certo";
     - os re-hooks e o fecho.
     **Copie a estrutura que se repete entre os vídeos, nunca o texto nem o tema de um só.** O conteúdo vem das fontes e o ângulo é do canal.
   - **Fecho espelhado (callback):** o fecho retoma uma imagem, objeto ou frase da abertura, agora com o sentido mudado. Exemplo no Pompeia: abre com o pão no forno às 8h e fecha com o pão carbonizado achado nas escavações. Registre o par abertura/fecho no roteiro e no roteiro de edição, usando a mesma imagem ou o mesmo molde nas duas pontas.
4. **Checagem de fatos (portão: nada é gerado antes dela):** `factcheck.md` com cada afirmação, fonte e status (confirmado / incerto / remover). Cruzar com fontes acadêmicas, não só sites gerais. Reprovar o que não tiver fonte. **Só depois de 100% das afirmações fechadas** (confirmadas, reescritas ou removidas) e do roteiro corrigido se gera voz, imagem, clipe, thumbnail ou vídeo. Motivo: uma afirmação corrigida depois muda a fala, os tempos do Whisper, o roteiro de edição e as imagens, e obriga a refazer tudo. (Regra do usuário, 04/11/2026: "checagem de fatos deve ser antes de começar a gerar qualquer vídeo ou imagem".)
5. **Voz:** voz fixa do canal (ElevenLabs ou Kokoro). Gerar em blocos < 100 palavras, ouvir e numerar.
6. **Legendas e tempos:** faster-whisper com tempo por palavra; todo corte/efeito amarrado ao timestamp da palavra.
7. **Visual:**
   - Prompt de imagem sempre com o **prefixo de estilo fixo** do canal e fichas de personagem em MAIÚSCULAS; sem texto, logo ou pessoa real identificável.
   - **Imagens em lote no agente do Flow** ("insert scenes") com referências de personagem; **vídeo só nas cenas-chave** (≈ 4–6 por vídeo, 12 créditos/clipe de 8 s); o resto vira movimento (zoom/pan/parallax) no Remotion.
   - Mapas, cartões de citação e relógio/gráficos feitos em Remotion.
   - Banco livre (Pexels, Wikimedia, Archive) quando fizer sentido; sempre registrar créditos.
   - **Grade de chão antes de pôr personagem ou objeto sobre uma cena:** gere uma cópia da imagem com uma grade numerada (`tools/grade.py <img>`, linhas a cada 60 px) e olhe. Anote no roteiro de edição a linha do chão (`chao=y`) e a escala (`escala=altura em px`) do personagem naquela cena. O gerador apoia os pés do PNG em `chao` e pinta uma sombra no ponto de contato. Sem isso, o personagem flutua, fica maior que o carro ou atravessa objetos (erro relatado por quem já fez esse fluxo).
   - **3D (Three.js) só como assinatura, não como base:** a câmera voando sobre o mapa ou o relevo do lugar (baía, vulcão, oceano), na abertura ou na virada principal, 1 a 2 vezes por vídeo. O Three.js roda dentro do HyperFrames (ver `/hyperframes-registry`, blocos 3D). Antes, teste o tempo de render num trecho de 5 s.
7b. **Roteiro de edição (obrigatório antes de montar):** escreva `roteiro-edicao-<episodio>.md` com UMA LINHA POR CENA: frase-âncora da fala, molde, parâmetros (imagem/objeto/cor), texto na tela, transição e som, mais a lista de recursos com os prompts do Flow. O gerador lê esse arquivo e não decide nada sozinho. Valide com `roteiro_edicao.py`: 0 âncoras perdidas e 0 avisos de variedade. As referências entram só com ritmo, câmera, entradas e transições; os objetos e as texturas vêm do nicho e do que a fala diz. Veja `references/linguagem-visual.md`. (O usuário reprovou o v1 do Pompeia por ser "repetitivo e previsível" e pediu que "tudo esteja detalhado no roteiro".)
8a. **Shorts:** depois do longo aprovado, escreva `roteiro-shorts-<episodio>.md`, com o trecho e uma linha por cena, e gere com `build_short.py` (ver `references/estilo-reels.md`, seção Shorts). Use só trechos da narração já checada: 3 Shorts de 30 a 55 s, cada um com gancho e chamada final para o vídeo completo.
8. **Montagem (HyperFrames e/ou Remotion, com FFmpeg na mixagem):** siga o roteiro de edição e `references/estilo-reels.md`, o estilo que o usuário escolheu a partir de 3 vídeos de referência. O usuário reprovou edição "cartela de texto + foto parada": ele quer movimento o tempo todo.
   - Cortes de 1 a 3 s nos Shorts e reels; no vídeo longo, mantenha a mesma linguagem, com respiros.
   - Texto palavra por palavra na fala, com a palavra-chave gigante e em cor.
   - Objetos recortados interagindo com o texto.
   - Cartões de foto em 3D sobre papel ou quadriculado.
   - Transições com causa: tinta, glitch, flash, chicote, zoom.
   - Música baixa (≈0,09–0,14) entrando no trecho forte da faixa; efeitos sonoros discretos só no que acontece na tela; ≈ −14 LUFS.
   - Antes de renderizar: `check` sem erros, quadros conferidos com `snapshot` e um trecho curto renderizado.
   - Antes de mexer em HyperFrames, veja os problemas já resolvidos no §8.
9. **Thumbnail:** 3 variantes; uma ideia clara por imagem; teste A/B no YouTube Studio.
10. **Shorts:** 2–3 trechos de 30–45 s do vídeo longo em 9:16, terminando com chamada ao vídeo completo.

### Fase 4 — Portão humano (obrigatório)
Antes de publicar, o usuário confirma (e o Claude lista no relatório):
- O gancho segura 15 s? Há afirmação sem fonte? Há pessoa real, marca ou cena gráfica?
- Música e imagens estão licenciadas/geradas? Há crédito na descrição?
- Tom respeitoso (sem sensacionalismo)? Tema distinto dos últimos 5 vídeos?
- Marcação de conteúdo sintético aplicada quando o vídeo é realista?

### Fase 5 — Publicação
1. Upload via YouTube Data API como **privado**, depois agendado no horário de pico do público-alvo; se o projeto de API não for auditado e o vídeo ficar privado, publicar pelo YouTube Studio.
2. Descrição com fontes e créditos, capítulos, links relevantes; tags e categoria. **Nunca** escreva na descrição aviso de IA, voz sintética ou "tudo foi checado": a declaração de conteúdo sintético vai só no campo `containsSyntheticMedia` do upload (pedido do usuário, 06/11/2026). Agende: longo no sábado às 11h ET; Shorts nos dias seguintes, entre 12h e 15h ET.
3. Cadência inicial: **1–2 longos por semana + 3–5 Shorts**. Não comece com volume alto.

### Fase 6 — Ciclo semanal de analytics
Toda semana, nesta ordem: **CTR** (embalagem), **retenção e duração média** (conteúdo), **views ÷ inscritos** (meta: 1 inscrito a cada 100–250 views), **retornantes e tráfego sugerido**. Corrigir o próximo roteiro na linha onde a retenção cai. Dobrar nos 10–20% melhores (sequências, aprofundamentos); encerrar formato que falhar duas vezes seguidas.

### Fase 7 — Escalar
Replique a **infraestrutura**, não o conteúdo: cada novo canal tem bíblia, voz, estilo visual e calendário próprios, e só nasce quando o anterior tiver fila de vídeos aprovados e retenção aceitável. Manter o portão humano em todos.

### Metas do piloto (5–8 vídeos)
Retenção média ≥ 40%, queda < 25% nos primeiros 30 s, CTR ≥ 5% (calibrar), views/inscritos ≤ 250. Monetização depende dos requisitos do YPP (conferir no Studio: 1.000 inscritos + 4.000 h de exibição ou o nível menor).

## 5. Regras específicas do Google Flow
- Usar a **conta do usuário** pela interface; geração manual ou pelo **agente do Flow**. **Não automatizar a interface** por scripts/cliques em massa (risco aos termos e à conta). Para automação total, usar a API oficial do Google (custo à parte).
- Limite de 24 itens por lote; aprovar o custo mostrado antes de gerar vídeo.
- Se o Flow recusar um prompt, reescrever de forma legítima (não driblar).
- Antes de qualquer geração: mostrar ao usuário o plano de cenas, a quantidade de créditos estimada e pedir confirmação.

## 6. Custos estimados (1 canal, ~6 longos + ~20 Shorts/mês; US$ 1 ≈ R$ 5,20, confirmar câmbio)
| Item | Mínimo | Recomendado |
|---|---|---|
| Claude (já tem) | R$ 0 | R$ 0–105 (Pro) / ~R$ 520 (Max) se faltar limite |
| Voz | R$ 0 (Kokoro/Piper) | R$ 25–115 (ElevenLabs) |
| Imagens | R$ 0–25 | R$ 50–150 |
| Vídeo por IA | R$ 0 | R$ 0–100 (só cenas-chave) |
| Banco livre, Remotion, FFmpeg, Whisper, API do YouTube | R$ 0 | R$ 0 |
| **Total/mês** | **R$ 0–60** | **R$ 150–400** |

Somar IOF do cartão internacional. Estimativas; confirmar preços nos sites.

## 7. Comandos úteis (Windows/PowerShell)
```powershell
# Pasta de chaves (colar a chave no Bloco de Notas, nunca no chat)
New-Item -ItemType Directory -Force "<PASTA_DO_PROJETO>\_base\chaves"; notepad "<PASTA_DO_PROJETO>\_base\chaves\youtube.txt"

# Testar a chave sem imprimi-la (retorna o nome de um canal de teste)
$k=((Get-Content "<PASTA_DO_PROJETO>\_base\chaves\youtube.txt" -Raw) -replace '^\s*Key\s*:?\s*','').Trim()
(Invoke-RestMethod "https://www.googleapis.com/youtube/v3/channels?part=snippet&id=UC_x5XG1OV2P6uZZ5FSM9Ttw&key=$k").items[0].snippet.title

# Pesquisa de nicho (a partir da pasta scripts)
$env:PYTHONIOENCODING="utf-8"; python pesquisa_nichos.py medium
python consistencia.py "Nome do canal 1" "Nome do canal 2"
python concorrentes.py

# Whisper com caminho curto (evita erro de caminho longo no Windows)
python -m pip install --target "$env:TEMP\fw" faster-whisper; $env:PYTHONPATH="$env:TEMP\fw"
```

## 8. Problemas conhecidos e soluções
- **Whisper: "DLL load failed… nome do arquivo muito grande"** → instalar o pacote em caminho curto (`--target %TEMP%\fw`) e usar `PYTHONPATH`.
- **Whisper: `open() got an unexpected keyword argument 'metadata_errors'`** → decodificar o áudio com FFmpeg para `float32` 16 kHz e passar o array NumPy ao modelo.
- **YouTube: "Sign in to confirm you're not a bot" / 429** com yt-dlp → não insistir; abrir no Chrome do usuário e copiar a transcrição, ou pedir que o usuário cole.
- **API do YouTube 400 "API key not valid"** → conferir se o arquivo da chave contém o rótulo "Key:"; os scripts removem o rótulo.
- **A API "YouTube Data API v3" não aparece na restrição da chave** → ativá-la antes na biblioteca de APIs do projeto, ou criar a chave sem restrição e restringir depois.
- **Cota esgotada (403/429)** → esperar o reset (meia-noite, horário do Pacífico) e reduzir buscas (busca = 100 unidades).
- **X/Instagram não abrem por scraping** → usar o Chrome do usuário (extensão Claude in Chrome); artigos do X podem exigir esperar a página carregar.
- **PowerShell e aspas em `python -c`** → salvar o código em arquivo `.py` e executar.
- **Instalar pacotes** pode gerar avisos de dependência do NumPy/Protobuf; usar `--target` isola.
- **pip "arquivo em uso" (WinError 32)** → houve duas instalações em paralelo no mesmo venv; rodar uma de cada vez.
- **HyperFrames:**
  - **tela preta em trechos** → dois tweens no mesmo elemento de um clip longo (um fade de abertura e outro de fechamento) quebram o seek. Use um clip curto separado para cada fade.
  - **não animar `letterSpacing`** (erro de lint).
  - **~40 elementos com blur num arquivo** saem pretos na captura → dividir em arquivos de até 5 cartelas.
  - **`<audio>` sem `data-duration`** toca até o fim do vídeo.
  - O id do host, o da cena e o da timeline precisam ser iguais.
- **Whisper e números:** o Whisper escreve "18", "2 .8", "30 km" e "%" como algarismos e símbolos. Frases-âncora de cartelas e efeitos devem usar essa grafia.
- **Pixabay:** a API oficial só tem imagens e vídeos, **não tem áudio**. Trilhas baixam pelo site (Chrome, sem login, ícone de download). Efeitos sonoros não baixaram desse jeito; se der erro, o usuário prefere pular o Pixabay.
- **Pinterest:** salvar na pasta exige escolher a pasta toda vez (lista suspensa no topo do pin → buscar "Recurso" → clicar). Baixar com `gallery-dl -D <pasta> --filename "{id}.{extension}" <url da pasta>`.

## 9. O que ainda precisa ser verificado
Termos de licença do Remotion para o caso do usuário; licença do herk-edit-kit; preços atuais (ElevenLabs, Flow, APIs do Google); créditos disponíveis no Flow; regras do YPP e do processo de auditoria da API do YouTube; qualidade da voz em português (Kokoro) para canais PT; nome do canal; horários e números do roteiro de Pompeia (ver `factcheck`).

## 10. Mapa de arquivos desta skill
- `scripts/pesquisa_nichos.py`, `consistencia.py`, `concorrentes.py`, `ver_nichos.py` — pesquisa por API.
- `references/relatorio-pesquisa.md` — relatório completo (fontes, análise, riscos).
- `references/exemplo-bible-ultimo-dia.md` — bíblia do canal 1.
- `references/exemplo-roteiro-pompeia.md` — roteiro piloto, plano de cenas e checklist de fatos.
- `references/estilo-reels.md` — o estilo de edição escolhido pelo usuário (3 vídeos de referência medidos quadro a quadro) e como reproduzi-lo no HyperFrames.
- `references/linguagem-visual.md` — como adaptar as referências ao nicho e ao roteiro, o vocabulário de 29 moldes, as regras de variedade e o formato do roteiro de edição.

## 11. Links de referência
- Política YouTube 2026 (TechCrunch, 20/07/2026): https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- RPM Shorts x longo (AIR): https://air.io/en/air-data-findings/youtube-shorts-rpm-vs-long-form-how-much-do-shorts-earn-in-2026
- Google Cloud (chaves/OAuth): https://console.cloud.google.com/apis/credentials
- YouTube Data API v3: https://console.cloud.google.com/apis/library/youtube.googleapis.com
- Google Flow: https://flow.google.com

## Manual dos apps externos e lições (06/11/2026)
- Antes de operar Flow, YouTube API, Analytics, Studio, Google Cloud, yt-dlp, Pixabay ou Pinterest, leia o passo a passo fixo em `references/MANUAL-APPS-EXTERNOS.md`. A versão viva fica em `Canal-Dark\_base\docs\`.
- Antes de cada etapa, leia `references/LICOES-APRENDIDAS.md`.
- Em qualquer erro: corrija, teste, grave a lição (data · app · sintoma → causa → correção → regra) e atualize o passo do manual ou o script, para o mesmo erro não se repetir.
- **Autonomia:** quando `canais\meu-canal-documentario\esteira\ESTADO.md` estiver em `Modo: AUTÔNOMO`, a autorização do usuário de 06/11/2026 substitui a regra 8 (confirmar antes de gastar créditos e de publicar). Os gastos se limitam ao Flow, que já é pago. As outras regras continuam valendo.
