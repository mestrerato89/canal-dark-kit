# Relatório: canais de YouTube automatizados (vídeos longos + Shorts)

Data: 02/11/2026. Base: o material que você enviou + pesquisa na web.

## 1. Resumo executivo

1. **Automatizar 100% é possível tecnicamente, mas é a estratégia mais arriscada.** Desde 16/07/2026 o YouTube deixou explícito que canais com muito conteúdo "genérico, repetitivo ou baseado em template" perdem a monetização (TechCrunch, 20/07/2026). Quase todas as ferramentas que você enviou (FacelessOS, MoneyPrinterTurbo, pipeline "tema → roteiro → stock footage → TTS") produzem exatamente esse tipo de conteúdo se usadas "no padrão".
2. **O caminho que recomendo: fábrica automatizada com "assinatura" e portão de qualidade.** Automatize pesquisa, roteiro, voz, montagem, legendas, thumbnail e agendamento; mas cada canal precisa de (a) um formato próprio com arco narrativo, (b) elementos visuais/voz exclusivos e (c) uma checagem humana rápida (5–10 min/vídeo) antes de publicar.
3. **Stack sugerida:** Claude Code + OpenMontage (pipelines prontos) ou Remotion (como no seu PDF), TTS de qualidade, Whisper para legendas, YouTube Data API para agendar. MoneyPrinterTurbo serve para protótipo, não para o canal principal.
4. **OpenBot não é ferramenta de vídeo.** É um app desktop para rodar times de agentes de IA. Pode orquestrar a produção, mas a **licença é PolyForm Noncommercial**, ou seja, uso comercial (canal monetizado) exige licença separada. Não vale o risco; Claude Code + scripts resolve.
5. **Os números dos posts ($60k/mês, $475/dia, $6–10k/mês) são marketing, não evidência.** Nenhum mostra extrato de receita; vários comentários (e um comentário no post do Ithielix) apontam canal sem aba de receita/não monetizado.

## 2. O que eu analisei (e o que NÃO consegui ver)

| Fonte | O que é | Leitura |
|---|---|---|
| nakagawakenzoo.github.io/automacao-de-videos | **FacelessOS**, app Windows, R$299 (de R$597), curso 7 dias, app liberado no 8º dia | Pipeline completo de 1 vídeo/dia, ~9 min, stock footage Pexels, ~US$0,47/vídeo |
| PDF "estudio de criativo" (sua pasta Downloads; a *pasta* com esse nome não existe, só o PDF) | Kit "Estúdio de criativos no Claude Code": Remotion + Whisper + skill própria | Edição de vídeo de avatar com cortes a cada 2s, stickers, legenda animada, SFX |
| @OpenBot_ | App de agentes de IA em equipe | Ver seção 5 |
| @arceyul | MoneyPrinterTurbo | Repo real, 137k stars, MIT |
| @0xForce_ | OpenMontage (pelo texto: "100+ tools, 700+ skills") | Repo real, AGPL-3.0 |
| @finnardley (3 posts) | Shorts "Roblox horror" feitos com Claude Code + Blender; prompt completo grátis | Aula de craft de edição (seção 6) |
| @aikaba_youtube | Canal japonês: 52 vídeos, 83 mil views, 1.420 inscritos; 4 dos 6 melhores sobre gatos | Insight: repetir o tema vencedor mudando só a pergunta |
| @OlatundeAI | Tutorial de documentário histórico com IA (5 ferramentas + CapCut) | Admite que "não é grátis" se usar vídeo IA |
| @heyliccia | Claude + pesquisa de canais virais infantis + animação IA, "$475/dia é a *claim*" | Cuidado: nicho infantil |
| @bruceradley / @bernirov | "$60k/mês com um canal, tudo grátis" (vídeo do YouTube) | Só o post; não vi o vídeo |
| @Ithielix | "Monetizar em 9 dias com Claude Opus 5.5" | Só o post; crítica nos comentários |
| @CamtoIke, @ChadAppDev, @eddieeizner | Nicho de baixa concorrência com Claude Code; artigo; "novo nicho viral" | **Os artigos/vídeos linkados não abriram**; só vi os posts |

Também vi na sua pasta Downloads um HTML "Material liberado: Google Flow cria vídeos de 1 minuto sozinha (Jéssica Freire)". Não analisei; posso fazê-lo se for relevante.

Limitação honesta: não consegui assistir nenhum dos vídeos/artigos externos, então não validei as "receitas" em si.

## 3. Regras do YouTube que decidem tudo

- **Julho/2025:** "repetitious content" virou **"inauthentic content"** (mass-produced/repetitivo).
- **16/07/2026 (TechCrunch):** três categorias não monetizáveis:
  1. Conteúdo genérico, repetitivo ou de template (feito facilmente com IA/CGI, pouca variação entre vídeos). Tutoriais que só reproduzem o que já existe também entram.
  2. Conteúdo "off-putting"/emocionalmente manipulativo (ex.: animal em perigo "resgatado"), com ou sem IA.
  3. **Personas de IA** falando de assuntos sensíveis: saúde, finanças, jurídico.
  - Canal com "muito" disso fica fora do YPP. O próprio YouTube diz que IA não é proibida; o alvo é "content farming".
- **Declaração de conteúdo sintético** é obrigatória para mídia realista alterada/gerada (o FacelessOS já marca).
- Fontes secundárias citam relatório da Kapwing (nov/2025) com 16 dos 100 maiores canais "AI slop" removidos; não verifiquei em fonte primária.
- **Implicação para "vários canais":** operar N canais com o mesmo template é o padrão que o sistema detecta. Cada canal precisa de identidade, formato e voz realmente distintos.

Elegibilidade ao YPP (do meu conhecimento, **confirme no YouTube Studio**): 1.000 inscritos + 4.000h de exibição em 12 meses ou 10M de views de Shorts em 90 dias (existe nível menor com 500 inscritos).

## 4. Economia: Shorts x longos x idioma

- Dados da AIR (274 canais): RPM de Shorts ≈ **3–14% do RPM de vídeo longo** na maioria dos nichos. Estimativas de blogs: Shorts US$0,03–0,10/1.000 views; longos US$1–30 conforme nicho.
- **Brasil:** Shorts ≈ US$0,045 RPM nos dados da AIR (bem abaixo de UK/Canadá/Alemanha). Não achei RPM de longo em PT-BR confiável.
- Conclusão: **o dinheiro está nos vídeos longos** (8–12 min, mid-roll) em idioma/nicho de CPM alto. Shorts servem para **descoberta e inscritos**, não como fonte principal de receita.
- Fazer o mesmo canal em PT e EN/ES (dublagem/localização) multiplica o alcance, mas cada versão tem de ser um canal separado com seu próprio calendário.
- Custo de produção observado: ~US$0,47/vídeo de 9 min no FacelessOS (nuvem); OpenMontage cita US$0,15–5+/vídeo conforme os modelos (orçamento padrão US$10). Ou seja, o custo é irrelevante: **o gargalo é diferenciação e retenção**.

## 5. As ferramentas, uma a uma

### OpenBot (@OpenBot_ / openbot.run)
- App desktop (Win/Mac/Linux, iOS/Android) que roda **agentes de IA como time** (Codex, Claude Code, Gemini, Grok, OpenCode, Cursor, Cline, modelos locais via Ollama). Agentes têm workspace próprio, trocam mensagens, fila de tarefas, navegador embutido; migra de modelo quando o plano acaba. Dados ficam no seu computador. Se posiciona como alternativa ao "Grok Bot".
- **Não gera vídeo.** É orquestração de agentes.
- **Licença: PolyForm Noncommercial 1.0.0**: grátis só para uso não comercial; uso comercial exige licença separada. Canal monetizado é uso comercial.
- Aviso do próprio site: "development preview"; agentes podem ler/alterar arquivos e rodar comandos sem pedir confirmação.
- Veredito: **não necessário**. Claude Code + subagentes + agendador fazem o mesmo para este caso, sem risco de licença. O código está em github.com/nightly-labs/openbot (não auditei).

### FacelessOS (R$299)
- Prós: pipeline pronto, multi-canal, retoma de falhas, agenda no YouTube privado→agendado, marca "conteúdo sintético", credita música.
- Contras: vídeo de **stock footage + narração IA + legenda dinâmica** é exatamente o template que a política de 2026 mira; todo comprador gera vídeos com a mesma estrutura ("8–9 min, 1.400 palavras, gancho + virada + CTA"); só Windows e PC ligado; você depende do autor para atualizações; app liberado só no dia 8. Resultados "não garantidos" (e a própria página diz).
- Veredito: **não compre**. Dá para montar algo melhor e seu com Claude Code (você já tem a base no PDF).

### MoneyPrinterTurbo (github.com/harry0703/MoneyPrinterTurbo)
- 137,3k stars, MIT. WebUI/API: tema → roteiro (LLMs diversos, inclui Claude) → TTS (Edge, ElevenLabs, Kokoro, etc.) → legendas → stock (Pexels/Pixabay/Coverr) → render 9:16/16:9; publica em TikTok/Instagram/Shorts. Roda em 4 cores/4GB RAM.
- Cuidados: a música padrão vem de vídeos do YouTube (risco de copyright); caminho com espaços/acentos no Windows dá erro.
- O tweet diz "6–10 mil dólares/mês": sem prova. E o próprio comentário ("vai inundar de lixo até o algoritmo banir") descreve o risco.
- Veredito: ótimo para **protótipo de Shorts** e para estudar o fluxo; não como canal principal.

### OpenMontage (github.com/calesthio/OpenMontage)
- AGPL-3.0. "Sistema agentic de produção de vídeo": 12 pipelines (explainer animado, documentário/montagem, avatar, talking head, clip factory, dublagem/localização, podcast→clips, screen demo, cinematic…), 100+ ferramentas (Kling, Veo 3.1, Runway, Seedance, FLUX, ElevenLabs, Piper, Suno, Remotion, FFmpeg…), 700+ arquivos de skills. Roda dentro de Claude Code/Cursor/Codex; opções **sem chave de API** (Piper, Wikimedia, NASA, Archive.org, Pexels…). Instalação: `git clone` + `make setup`. Python 3.10+, Node 18+, FFmpeg.
- Atenção: AGPL (se você oferecer como serviço, exige abrir o código; uso interno para produzir vídeos, em geral, não aciona isso, mas confirme com cuidado se pretende vender o sistema).
- Veredito: **melhor base pronta** para pipelines de vídeo longo (documentário, explainer).

### Seu "Estúdio de criativos" (PDF)
- Remotion + Whisper + skill `criativo-video` no Claude Code: cortes a cada 2s, takes de apoio, stickers IA (≈US$0,006/cartela), legenda com palavra-chave grande, SFX. Remotion é grátis até 3 pessoas.
- É a melhor **camada de edição/acabamento** para dar "cara de editado" aos vídeos. Atenção: takes do Pinterest são de terceiros (risco de claim/derrubada); para canal monetizado use mídia própria, gerada ou de banco livre.

### Ferramentas auxiliares que valem a pena (adicionadas em 02/11/2026)
- **backgroundremover** (github.com/nadermx/backgroundremover, ~8,1 mil estrelas, código MIT, modelos Apache 2.0): remove o fundo de imagem e vídeo pela linha de comando (saída em .mov transparente, GIF, máscara). Usa GPU se houver, senão CPU. Uso no plano: recortar personagens/objetos gerados para colocar sobre cenas no Remotion. Limite: falha em cabelo/pelo e quando a cor do objeto é parecida com o fundo. (Só li a página inicial; não testei.)
- **herk-edit-kit** (github.com/nateherkai/herk-edit-kit, ~2,5 mil estrelas): 15 skills para Claude Code/Codex (corte de silêncio e de erros, edição de Shorts, 406 cartões de motion graphics em HyperFrames/GSAP). Requer Node 22+, Git, FFmpeg e Chrome. Uso no plano: cortar silêncio, montar Shorts e reaproveitar os cartões de animação. **A licença não aparece na página: confirme antes de usar em canal monetizado.** É voltado a editar vídeo próprio (talking head), então é só um complemento para canal sem rosto. (Não testei.)
- **Reel @matheusolivsilv (Instagram):** mostra Claude Code (Opus 5.5) + Remotion editando e animando vídeo; confirma a camada de edição já prevista (Remotion), sem novidade sobre nicho ou retenção.
- Descartados: **NarratoAI**, porque o foco é narrar e cortar filmes e séries de terceiros (risco de direitos autorais e de conteúdo reutilizado).

## 6. O que os posts ensinam de aproveitável (sem o hype)

1. **Receita de edição do Finn (Roblox horror)**, copie os princípios, não o nicho: legenda palavra a palavra, corte a cada 0,5–2,5s (mediana ~1,25s), cada corte/SFX amarrado ao **timestamp da palavra** (Whisper), ducking de música sob a voz, silêncio de 3s antes do clímax, loudness -14 LUFS, "nenhum frame parado". Isso é o que dá retenção. **Riscos:** Roblox é IP de terceiros (ele diz não usar assets), e os comentários apontam bots nos views e "TikTok infestado dessas contas".
2. **Insight do canal japonês de gatos:** 1 pergunta por vídeo; quando um vídeo acerta, **repetir o tema mudando só a pergunta**. É uma estratégia de série (boa), diferente de clonar template.
3. **Pesquisa de nicho com Claude Code** (CamtoIke, heyliccia): minerar canais pequenos com vídeos de muitos views ("outliers"), que mostram demanda sem competição. Dá para automatizar com a YouTube Data API.
4. **Documentário histórico (OlatundeAI):** história → cenas → vídeo/imagem → voz → CapCut. Funciona em longo, mas ele mesmo diz que não é grátis se usar vídeo IA.
5. **Nicho infantil / animais em perigo:** evitar. Infantil tem restrições (COPPA, sem anúncios personalizados) e "animal em perigo" está na lista de conteúdo off-putting.

## 7. Arquitetura recomendada

```
[Pesquisa de nicho/outliers]  → YouTube Data API + Claude (planilha de ideias)
        ↓
[Bíblia do canal]  → persona de narrador, formato fixo, paleta, ritmo, regras de roteiro
        ↓
[Roteiro]  → Claude com arco: gancho (0–15s) → promessa → viradas → payoff → open loop p/ próximo vídeo
        ↓              (checagem de fatos + originalidade: ponto de vista/análise, não resumo da Wikipédia)
[Voz]  → ElevenLabs (nuvem) ou voz local; 1 voz fixa por canal
        ↓
[Visual]  → misture: imagens/vídeo gerado + stock + motion graphics (Remotion) + mapas/gráficos/dados
        ↓
[Legendas + sincronia]  → Whisper word-level → cortes/SFX/ducking pelo timestamp
        ↓
[Thumbnail + título]  → 3 variantes; teste A/B no YouTube Studio
        ↓
[PORTÃO HUMANO 5–10 min]  → assistir hook, conferir fatos/imagens/claims, aprovar
        ↓
[Upload]  → YouTube Data API como privado → agendado no pico; marcar "conteúdo sintético"
        ↓
[Feedback]  → Analytics API → retenção por vídeo → Claude ajusta ganchos/temas
```

Pontos técnicos do upload (do meu conhecimento; verifique): projetos de API não auditados enviam vídeos como **privados** até passar auditoria do YouTube; `videos.insert` custa ~1.600 unidades de uma cota diária padrão de 10.000 (≈6 uploads/dia/projeto). Para vários canais, planeje a auditoria ou aprove/publique manualmente pelo Studio.

## 8. Como "não parecer genérico" (o ponto central)

- **Formato proprietário por canal:** nome do quadro, estrutura repetível mas não idêntica, voz/persona consistente (um "autor" por canal).
- **Ângulo, não tema:** "por que X acontece" com dado, comparação ou hipótese, em vez de resumo.
- **Variação programada:** 3–4 estruturas de roteiro por canal rodando em rodízio; durações diferentes; abertura sempre diferente.
- **Ativos exclusivos:** estilo visual próprio (ilustração consistente, mascote, mapas), trilha própria, tipografia/paleta da marca.
- **Fatos verificados + fontes** na descrição. Evite alegações de saúde/finanças/jurídico (categoria 3).
- **Evite imagem repetida e stock genérico** (o FacelessOS vende "sem imagem repetida", mas o vídeo ainda é stock).

## 9. Likes, comentários e views (sem fraude)

- Não compre engajamento nem use bots: viola as políticas e, como os comentários dos posts mostram, o público já desconfia ("full of bots").
- O que move engajamento: **hook forte em 3s**, loops abertos, uma pergunta específica no fim do vídeo + comentário fixado com uma opinião polêmica (não ofensiva), respostas aos comentários nas primeiras horas, Shorts que apontam para o vídeo longo, séries numeradas, playlists.
- Métrica-mãe: **retenção média e CTR**; ajuste hook e thumbnail com base nela, semanalmente.

## 10. Plano em fases

**Fase 0 (1 semana):** escolher 2–3 nichos por pesquisa de outliers; definir bíblia de cada canal; criar canais (cada um com e-mail/identidade própria, sem automatizar a criação).
**Fase 1 (2 semanas):** montar o pipeline com Claude Code + OpenMontage/Remotion para **um** canal; testar 5–10 vídeos longos + 15 Shorts com portão humano.
**Fase 2 (4–6 semanas):** medir retenção/CTR, matar o que não funciona, dobrar nos temas que decolam (estratégia do canal de gatos).
**Fase 3:** replicar a *infraestrutura* (não o conteúdo) para os outros canais; só então ligar agendamento automático e reduzir o portão humano.
**Expectativa realista:** atingir o YPP leva meses; a maior parte dos canais não monetiza. Não confie em receita antes de ter dados do seu próprio Studio.

## 11. Riscos resumidos

| Risco | Mitigação |
|---|---|
| Desmonetização por conteúdo genérico/em massa | Formato único por canal, ângulo próprio, portão humano |
| Strike de copyright (música/takes de terceiros) | Só música licenciada/gerada; sem Pinterest/clipes de terceiros em canal monetizado |
| Licença (OpenBot noncommercial, AGPL) | Evitar OpenBot; ler AGPL antes de redistribuir |
| Alegações infladas dos "gurus" | Tratar como hipótese; testar com seus dados |
| Persona IA em saúde/finanças/direito | Evitar esses nichos |
| Dependência de ferramenta paga de terceiros (FacelessOS) | Construir stack própria |
| Conta/canais ligados entre si | Identidades, formatos e infra separados |

## 12. Adendo: o que os artigos e vídeos dos posts realmente dizem (lidos em 02/11/2026)

**Artigos (lidos pelo Chrome logado)**
- **@CamtoIke, "How to Grow a Faceless YouTube Channel"** (10 passos): nicho por *outliers* (vídeos com várias vezes a média do canal), formato repetível, "bíblia do canal" colada em todo prompt, prompts encadeados (ângulo → outline → seções → enxugar → "critique os 20% mais fracos"), pesquisa com fontes próprias, open loops e re-hooks a cada 60–90 s, título/thumbnail antes do roteiro, ciclo semanal CTR → retenção → retornantes, Shorts como funil, contratar editor → thumbnail → pesquisador → roteirista, diversificar receita (afiliado, patrocínio, produto). Reforça a recomendação das seções 7–8.
- **@aikaba_youtube (japonês), 5 canais um mês depois:** o que sustenta um canal é a **taxa de inscrição** (views ÷ inscritos). Canais com 1 inscrito a cada 55–220 views continuavam recebendo views em vídeos novos; os de ~700–860 views por inscrito voltaram a centenas de views por vídeo depois do pico. Um canal que publicava 2 vídeos/dia de 2 h teve 188 mil views em 13 dias e depois ~890 views/vídeo. Um canal viral teve 13 vídeos removidos. Conclusão prática: **meça views/inscritos e não escale volume antes de ter retenção**.
- **@ChadAppDev:** contas de TikTok em massa com e-mails "Hide My Email" do iCloud. Fora do escopo e é criação de contas em massa; evitar.
- **@0xrux, "$41k/Month Using Claude AI"** (citado no post da @heyliccia, publicado em 28/07/2026): nichos "High-RPM Triangle" (finanças, tech/IA, mini-documentários de negócios), prompt de 1.500 palavras com "curiosity loop a cada 45 s", ElevenLabs + Midjourney/Flux + Runway/Pika + CapCut, produção em lote, 40% do tempo em título+thumbnail. **Sem nenhuma prova de receita**; e finanças é o nicho mais sensível à regra de persona de IA.

**Vídeos (áudio baixado e transcrito com Whisper)**
- **@bruceradley e @bernirov ("$60k/mês"):** é a **demo de uma ferramenta paga, o TubeGen.ai, com link de indicação**. O vídeo nem afirma "$60k/mês"; mostra canais de terceiros (ex.: US$25 mil em 28 dias, US$1.500/mês, RPM de US$25 em vídeos de 2 h; outro com 5 vídeos e ~3 mi de views cada) e ensina a **copiar o canal alheio**: raspar os títulos de um canal, gerar "um título parecido", treinar o estilo com os 4 vídeos mais populares dele ("copiar a estrutura… como se o roteirista dele tivesse escrito"), clonar a thumbnail com "similaridade 60–70%". Roteiro de 1.600 palavras, imagens low-poly animadas, voz de IA, ~20 minutos por vídeo. **É o padrão mais exposto à política de conteúdo repetitivo/inautêntico e a problemas de direitos/semelhança**; não recomendo.
- **@Ithielix ("monetizar em 9 dias com Opus 5.5"):** mostra analytics de um canal com ~6,4 mi de views em 48 h, mas **não mostra receita nem monetização**, e o nicho é escondido de propósito. O método: Claude Code (Opus, esforço máximo) + MCP da **Higgsfield** (5–10 imagens por vídeo, ~11 créditos cada, fundo removido) + **Remotion** para animar + **ElevenLabs** para voz sincronizada. Fluxo em prompts: 1) plano/roteiro, 2) prompts de imagem escritos pelo Claude, 3) animação, 4) versão longa. Custo citado: US$1,48 em imagens para um Short de 34 s; 2 min de vídeo longo em ~30 min. Vende uma comunidade de US$29/mês. **Tecnicamente é a mesma arquitetura que recomendo** (Claude Code + Remotion + TTS); a lição é o *método de prompts em etapas*, não a promessa de "9 dias".
- **@0xForce_ (OpenMontage):** vídeo de 30 s promocional, repete o texto do post.
- **@heyliccia:** o áudio não gerou transcrição útil (só música/uma palavra).
- **@eddieeizner:** post de imagem (sem vídeo) que marca **@tubegenai**, ou seja, também é divulgação da mesma ferramenta.
- **Tutorial do @OlatundeAI (YouTube, 35 min, transcrição enviada por você):** documentário de 5 min ("Great Stink" de Londres, 1858). Fluxo: 1) roteiro com prompt pronto no Claude (país/idioma/duração), 2) prompt que quebra a história em 29 planos de 8–10 s com "ficha" de personagem, 3) prompt que junta tudo num arquivo único e cola no **Google Flow** (texto→vídeo, máximo 24 por lote; conta grátis = 50 créditos/dia ≈ 5–10 vídeos), 4) voz no **MiniMax** (10 mil créditos grátis/mês), 5) trilha no **Flow Music**, 6) edição **manual no CapCut** (cortes na última palavra da fala, transição "mix" 0,2 s), 7) thumbnail no ChatGPT a partir de um frame.
  - *Aproveitável:* a sequência de prompts em etapas, a divisão em planos curtos, a ficha fixa de personagem, o corte na última palavra.
  - *Problemas:* muita etapa manual (não é automação), ele troca nomes por "shield" para **driblar o filtro** do Flow com pessoas reais (não fazer), formato genérico e fácil de copiar (alvo da política de 2026), roteiro sem checagem de fatos (a própria transcrição tem erros), nenhuma prova de resultado do canal.

- **AIpreneur, "Stop Copying YouTube Channels. Use This AI Automation Instead!" (YouTube, 13:42, 09/09/2026; transcrição lida pelo Chrome):** carrega os 10–15 vídeos mais vistos de **um** canal monetizado no **NotebookLM**, pede a "fórmula do canal" (público, temas, tom, ganchos, estrutura), gera nomes, 10 ideias, roteiro "no mesmo gancho/ritmo/estrutura" e um "diretor visual" (fichas de personagem + tabela cena/prompt de imagem/prompt de animação). Depois gera tudo em lote no **Google Flow** pelo **agente do Flow** ("insert scenes"), voz no ElevenLabs e montagem no CapCut.
  - *Aproveitável:* o agente do Flow gera as cenas em lote **dentro do próprio Flow**, sem automatizar a interface (segundo o vídeo, **imagem ilimitada**, **vídeo ≈ 12 créditos por clipe de 8 s**, 50 créditos grátis/dia ≈ 4 clipes; não verifiquei no Flow); o prompt do "diretor visual" é bom (fichas em maiúsculas, paleta fixa, sem texto/logo/pessoa real); o NotebookLM serve para pesquisa e checagem **com as suas próprias fontes**.
  - *Problemas:* decodificar **um único** canal e gerar "exatamente na estrutura dele" é clone de formato (categoria 1 da política de 2026; comentário do próprio vídeo: "cópias de cópias"); o exemplo é psicologia/autoajuda (encosta na categoria 3); o "um clique" do NotebookLM dá o mesmo estilo para todo mundo; a thumbnail "canal de exemplo" é maquete e os números (82 mil/109 mil inscritos, US$ 3.700/mês) são estimativas de terceiros; o título interno ("Clone ANY channel") contradiz a descrição; comentários dizem que o link do checklist está quebrado e que o Flow "gera lixo" sem os prompts exatos.
  - *Como adaptar:* decodificar **8–10 canais** (não 1) e combinar com a bíblia do canal e um ângulo próprio.
- **Conta do Google Flow do usuário (verificado em 02/11/2026 pelo Chrome):** logada, plano **PRO**, banner: "Your Google AI plan now comes with 50 additional Flow credits daily". Nada foi gerado. Não localizei o saldo total de créditos. Não conheço API oficial do Flow; a rota oficial para automação total é a API do Google (Gemini/Vertex: Veo/Imagen), cobrada à parte; confirme preços.

**Respostas com links:** abri as respostas dos posts do @bruceradley, @Ithielix e @eddieeizner e não vi link externo novo (só réplicas do autor e anúncios). Não varri as respostas de todos os 13 posts.

**Leitura crítica:** dos 13 posts, vários são **divulgação disfarçada** de ferramenta ou comunidade (TubeGen com indicação, Higgsfield, comunidade paga, prompts em Google Docs, cursos). Nenhum mostrou extrato de receita do YouTube.

## 13. Passo a passo para o objetivo: vários canais automatizados, longos + Shorts

**Premissa:** automatizar a *produção*, não a *decisão*. Um humano aprova nicho, formato e cada vídeo (5–10 min), pelo menos até ter dados.

### Etapa 0: decisões (dia 1)
1. Escolha **2–3 nichos** de interesse real seu, com CPM razoável e **sem** saúde/finanças/jurídico (categoria 3 da política), nada infantil e nada de "animal em perigo".
2. Escolha o idioma de cada canal. PT-BR rende pouco por view; EN/ES rendem mais. Um canal = um idioma.
3. Abra cada canal com identidade própria. Não automatize a criação das contas.

### Etapa 1: pesquisa de nicho por outliers (dias 1–3)
1. Para cada nicho, liste 20–30 canais pequenos/médios.
2. Script com a YouTube Data API: para cada canal, compare as views de cada vídeo com a média do canal e marque quem passou de ~3×.
3. Claude agrupa os outliers por tema/formato/título/thumbnail e responde: "o que se repete e o que ainda não foi feito?".
4. **Saída:** uma lista de temas com demanda + 2–3 formatos candidatos por nicho. Priorize canais pequenos que explodiram (demanda sem concorrência).

### Etapa 2: bíblia do canal (dias 3–4)
Um arquivo `bible.md` por canal com: público (o que já sabe, do que está cansado), voz do narrador (tamanho de frase, frases proibidas, humor), 2–3 formatos com tempo de cada bloco, estilo visual fixo (paleta, tipografia, tipo de imagem), regras de fatos (sempre citar fonte), e 3–5 roteiros-modelo seus. **Esse arquivo é o que impede o canal de parecer genérico.** Cada canal tem a sua.

### Etapa 3: ambiente (dias 4–5)
- Claude Code, Python 3.10+, Node 18+, FFmpeg, Whisper, Remotion e **OpenMontage** (`git clone … && make setup`).
- Chaves: LLM (Claude), TTS (ElevenLabs ou voz local grátis), gerador de imagem/vídeo (um só no começo), YouTube Data API/OAuth. Guarde as chaves em arquivo fora das pastas de projeto, nunca no chat.
- Uma pasta por canal: `bible.md`, `ideas.csv`, `videos/AAAA-MM-DD-slug/`, `analytics.csv`.

### Etapa 4: o pipeline por vídeo (dias 5–14: construir e testar com 1 canal)
Cada passo grava um arquivo, e o Claude Code roda tudo em sequência:
1. **Ideia:** escolhe o próximo tema da lista, define título + thumbnail antes do roteiro.
2. **Pesquisa:** coleta fontes (artigos, filings, documentos) e salva em `sources.md`. Toda afirmação importante precisa de fonte.
3. **Roteiro em etapas:** ângulo → outline → seções → enxugar → "critique os 20% mais fracos". Gancho com o payoff nos primeiros 15 s, open loop, re-hook a cada 60–90 s, CTA com pergunta específica.
4. **Verificação:** o Claude cruza o roteiro com `sources.md` e lista as claims sem fonte. Reprova se houver.
5. **Voz:** TTS com a voz fixa do canal.
6. **Legendas e tempos:** Whisper com tempo por palavra.
7. **Visual:** misture imagens/vídeo gerados (fichas de personagem fixas), motion graphics/gráficos/mapas em Remotion e banco livre (Pexels, Wikimedia, Archive). Evite o mesmo estilo de clipe de 8 s repetido. **Com a sua conta do Flow (PRO):** use o agente do Flow ("insert scenes") para gerar as imagens em lote (ilimitadas, segundo o vídeo da AIpreneur) e reserve o vídeo (≈12 créditos por clipe de 8 s) só para cenas-chave; o resto vira movimento no Remotion. Não automatize a interface do Flow; para automação total use a API oficial do Google (custo à parte).
8. **Montagem em Remotion/FFmpeg:** cortes e efeitos amarrados ao tempo de cada palavra, ducking da música, -14 LUFS, legenda animada. Sem frame parado.
9. **Thumbnail:** 3 variantes por vídeo.
10. **Shorts:** o Claude escolhe 2–3 trechos de 30–45 s, reformata em 9:16 e termina com chamada para o vídeo longo.

### Etapa 5: portão humano (sempre, 5–10 min por vídeo)
Checklist: o gancho segura 15 s? Há alguma afirmação sem fonte? Alguma imagem de pessoa real ou marca? A música é licenciada/gerada? O tema é distinto dos últimos 5 vídeos? Algum risco de política (persona de IA em assunto sensível, conteúdo perturbador)? Só então vai para a fila.

### Etapa 6: publicação (a partir da semana 3)
- Upload pela API como **privado**, agendado no horário de pico, com a marcação de **conteúdo sintético** quando o vídeo for realista, descrição com fontes e créditos.
- Se o projeto de API ainda não passou na auditoria do Google, o upload pode ficar privado; nesse caso você publica pelo Studio (confirme na sua conta).
- Cadência inicial: **1–2 longos por semana + 3–5 Shorts**. Volume alto cedo demais é o que derruba canais.

### Etapa 7: ciclo semanal de analytics
Toda semana: 1) CTR → ajuste título/thumbnail, 2) retenção por vídeo → o Claude aponta a linha onde cai e corrige o próximo roteiro, 3) **views ÷ inscritos** (meta: cada 100–250 views gerando 1 inscrito), 4) retornantes e tráfego sugerido. Dobre nos 10–20% melhores com sequência/aprofundamento; encerre formato que falhar duas vezes.

### Etapa 8: engajamento (sem fraude)
Gancho forte, pergunta específica no fim, comentário fixado com uma opinião, responder comentários nas primeiras horas, séries numeradas e playlists, Shorts apontando para o longo. Nada de compra de likes, bots ou comentários falsos.

### Etapa 9: escalar para vários canais (só depois do 1º funcionar, mês 2–3)
Replique a **infraestrutura**, não o conteúdo: mesma pipeline, `bible.md` diferente, voz diferente, estilo visual diferente, calendário diferente. Um novo canal só entra quando o anterior tiver fila de vídeos aprovados e retenção aceitável. Mantenha o portão humano em todos.

### Etapa 10: metas realistas
- **Mês 1:** pipeline rodando com 1 canal; 4–8 longos; aprender com retenção.
- **Meses 2–3:** 2º canal; achar 1–2 formatos que "puxam" inscritos.
- **Meses 4–6+:** perseguir os requisitos do YPP (confirme no Studio: 1.000 inscritos + 4.000 h, ou nível de 500 inscritos).
- Receita: tratar como **incerta**. Diversifique com afiliado/patrocínio/produto. Não planeje sua renda em cima dos números dos posts.

### Orçamento estimado (por mês, 1–2 canais)
TTS + imagem/vídeo gerados + LLM: ~US$20–150 conforme o gerador de vídeo (imagem estática é bem mais barato que vídeo IA). OpenMontage tem opções sem chave de API para testar de graça.

### Primeiros 7 dias (resumo)
1. Escolher nichos. 2. Rodar a pesquisa de outliers. 3. Escrever a bíblia de 1 canal. 4. Instalar o ambiente. 5. Gerar **1 vídeo de teste** só para você, ponta a ponta. 6. Corrigir o que parecer genérico. 7. Escolher título/thumbnail e só então criar o canal para publicar.

## Fontes
- TechCrunch, "YouTube clarifies policies around AI slop and upsetting videos", 20/07/2026: https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/
- AIR Media-Tech, Shorts RPM vs long-form: https://air.io/en/air-data-findings/youtube-shorts-rpm-vs-long-form-how-much-do-shorts-earn-in-2026
- Social Media Today, esclarecimento de "inauthentic content": https://www.socialmediatoday.com/news/youtube-clarifies-monetization-update-inauthentic-repeated-content/752892/
- OpenBot: https://openbot.run · código: https://github.com/nightly-labs/openbot
- MoneyPrinterTurbo: https://github.com/harry0703/MoneyPrinterTurbo
- OpenMontage: https://github.com/calesthio/OpenMontage
- FacelessOS: https://nakagawakenzoo.github.io/automacao-de-videos.html
- Posts do X enviados por você (lidos em 02/11/2026).
