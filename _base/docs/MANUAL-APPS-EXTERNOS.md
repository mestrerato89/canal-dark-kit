# Manual dos apps externos: Meu Canal Documentário

Passo a passo fixo para operar cada app de fora. Siga na ordem, sem improvisar.

- Antes de usar qualquer app, leia também `LICOES-APRENDIDAS.md`, que lista os erros já vistos e como evitar.
- Se um passo daqui falhar, siga o **protocolo de erro** no fim deste arquivo.
- Para alterar este manual, edite o passo, anote a data e registre a lição.

---

## 1. Google Flow (imagens e clipes)
**Conta:** a do usuário, plano PRO, logada no Chrome dele.
- O saldo é de cerca de 1.050 créditos por mês e o limite renova no dia 23.
- O plano dá +50 créditos extras por dia.

**Endereço:** https://labs.google/fx/pt/tools/flow

### 1.1 Preparar
0. **Escolha o Chrome DESTE PC antes de tudo.** O usuário tem outro PC também conectado à conta. Rode `list_connected_browsers` e use `select_browser` no que tem `onThisComputer: true`; nunca opere o Chrome de outro PC (os downloads não chegam aqui). Se nenhum tiver `onThisComputer` (o campo pode faltar), confira `Get-Process chrome`: Chrome local fechado = o navegador listado é do outro PC (corrigido em 11/11). Se nenhum for deste PC, abra o Chrome local (passo 2). Abra o Chrome **uma vez só** e no fim da etapa feche a aba `about:blank` que o Start-Process criou (as outras abas são do usuário, restauradas pelo próprio Chrome: não mexa).
1. Carregue as ferramentas do Chrome numa só chamada de ToolSearch:
   `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__find,mcp__claude-in-chrome__list_connected_browsers,mcp__claude-in-chrome__select_browser`
2. Rode `tabs_context_mcp`. Se responder "not connected" (Chrome fechado): Antes de desistir, abra o Chrome você mesmo: rode no PowerShell `Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" "about:blank"`, espere ~20 s (Monitor ou um loop curto), rode `list_connected_browsers` e depois `tabs_context_mcp`. Repita esse ciclo até 3 vezes. Só pare se continuar desconectado depois disso. O Chrome abre no perfil do usuário, com a extensão e o login do Flow já salvos. Se ainda assim não conectar, **pare**: registre "Chrome indisponível" e avise o usuário. Não use outro navegador.
3. Abra uma **aba nova** (`tabs_create_mcp`) e navegue até o Flow. Nunca use as abas do usuário.
4. Tire um screenshot e confira o selo **PRO** e o avatar da conta. Se aparecer uma tela de login, **pare**: não digite senha e avise o usuário.
5. Crie um projeto novo com o nome do episódio, por exemplo "EP02 Titanic", ou abra o que já existir com esse nome.

### 1.2 Gerar imagens (0 crédito)
1. **Modelo:** Nano Banana 2.1, no modo imagem. Confira na tela que o custo mostrado é **0 crédito** antes de enviar.
2. **Proporção:** 16:9 para o longo e 9:16 só para os recursos dos Shorts. Use 2 opções por pedido.
3. **Prompt:**
   - todo prompt começa pelo **prefixo de estilo do canal**, o mesmo do Pompeia; veja `prompts-pompeia-flow.md` e adapte a época, sem mexer no resto;
   - nunca use nomes de pessoas reais, e mostre figuras só como silhuetas ou de costas;
   - em **textura ou fundo vazio**, tire do prefixo a frase "figures only as silhouettes or seen from behind" e feche o prompt com "No people, no figures" (corrigido em 10/11);
   - se o Flow recusar, reescreva o prompt de forma legítima. **Nunca drible o filtro.**
4. **Antes de clicar em gerar:** tire um screenshot da caixa de prompt e confirme que o texto é exatamente o do arquivo de prompts, sem resto de texto anterior nem palavra digitada por clique errado.
5. Envie em ritmo humano, **um pedido por vez**: espere aparecer o resultado antes do próximo. Nada de laço em massa.
6. Faça no máximo **2 tentativas por imagem**. Se as 2 falharem na revisão, troque por outra cena ou por um molde sem imagem, como texto, número ou mapa.
7. **Não use** "2K aprimorada" nem 4K: elas podem cobrar créditos ou exigir upgrade. A imagem padrão de 1376×768 aguenta ser ampliada 1,4× para 1080p.

### 1.3 Gerar clipes (gasta créditos)
1. Gere clipes só nas cenas que o `roteiro-edicao-<tema>.md` marcar como `clipe`, de 4 a 6 por vídeo.
2. **Modelo:** Omni 1.1 Flash, 720p, 4 s, no **modo Frames**, **x1** (o padrão é x2 e custa o dobro), a partir da imagem já aprovada da cena. Caminho: seletor do modelo → Vídeo → Frames → 720p → 4s → x1 → Esc; "Início" abre o seletor de quadro: busque por palavra do **título automático** (ex.: "erupt", "wave"), confira a prévia contra a escolhida e clique em "Incluir no comando". Custo em 10/11: **7 créditos por clipe**. O clipe baixa como `.mp4` direto, sem zip (corrigido em 10/11).
3. **Antes de gerar:** leia o custo mostrado na tela e o saldo no menu da conta. Anote os dois em `revisao-imagens-<tema>.md`.
   - Referência do Pompeia: 6 clipes custaram 46 créditos.
   - Se o saldo for ficar abaixo de 200, gere só os 2 clipes mais importantes e anime o resto com zoom no HyperFrames.

### 1.4 Baixar
1. Baixe pelo **ícone de download na lista ou galeria**, sem abrir o visualizador, que costuma travar a aba. Em imagens, o ícone é "Baixar lote" (zip com as 2 opções). Na lista, cada linha mede ~303 px: 11 ticks de rolagem ≈ 3 linhas − 11 px (10/11). **Lote grande (11/11):** pelo `javascript_tool`, rolar o container `.cdk-virtual-scrollable.page-container` (`scrollTop = i*371`, linhas de 371 px CSS) e esperar (polling de 400 ms, até ~8 s) aparecer o "Baixar lote" cujo topo fica entre 30 e 220 px e clicá-lo, com 2,5 s entre cliques, guardando o texto do prompt da linha (corrigido em 18/11: espera fixa perdeu metade das linhas); os arquivos chegam como `download (k).zip` na ordem dos cliques (k = 0 é a linha mais recente). Clipes: botão "Fazer o download" (mp4 direto).
2. Se a aba travar, feche-a, abra uma aba nova no mesmo projeto e continue de onde parou.
3. Os arquivos chegam em `Downloads`, às vezes em zip, com títulos automáticos. Faça assim:
   - mova-os já para `canais\<canal>\episodios\epNN-<tema>\producao\longo\assets\img` (ou `clips`);
   - monte uma folha de quadros com ffmpeg `tile` para identificar cada imagem;
   - renomeie para `cena-NN.jpg`.
4. Não deixe nada em `Downloads`. Os zips já extraídos vão para a Lixeira.

### 1.5 Revisar
Em `revisao-imagens-<tema>.md`, faça uma linha por cena com: opção escolhida, motivo e problemas. Reprove a imagem se tiver:
- pessoa real reconhecível;
- texto ou letra deformada;
- anacronismo gritante;
- mãos ou rostos deformados em primeiro plano;
- marca d'água;
- estilo fora da paleta do canal.

### 1.6 Recortar
- Objetos e personagens: `C:\estudio-criativos\venv\Scripts\rembg.exe i entrada.png saida.png`.
- Antes de pôr um personagem sobre um cenário, faça a grade de chão (`chao=`, `escala=`).

---

## 2. Envio e agendamento: SEMPRE pelo YouTube Studio no Chrome (desde 11/11/2026)
**Regra do usuário (11/11):** os vídeos são postados manualmente pelo Studio no Chrome deste PC. **Não use a API para enviar.** No teste A/B, o Short postado fora da API teve 8 views na primeira hora, e os enviados pela API ficaram em 0 impressões. A API continua só para LER: conferir status e analytics.

**0. Navegador:** `list_connected_browsers` → `select_browser` no que tem `onThisComputer: true`. Abra `https://studio.youtube.com` e confira se o canal no menu da esquerda é **Meu Canal Documentário**. Se for outro canal ou pedir login, **pare** e avise o usuário. Não troque de conta e não digite senha. Se o Chrome foi aberto por Start-Process, a aba `about:blank` fica na frente da aba do Studio: o `abrir_arquivo.ps1` ativa a aba do Studio sozinho; no fim, feche a `about:blank` pela acessibilidade (selecionar a aba + botão "Fechar", ver LICOES 12/11), nunca com Ctrl+W (corrigido em 12/11).

**1. Mandar o arquivo: MÉTODO PRINCIPAL (12/11) = `upload\enviar_lote.ps1`, só cliques reais.** Com a extensão conectada, o Chrome não abre a janela de arquivos (barra "Claude começou a depurar"). Rode `powershell -NoProfile -ExecutionPolicy Bypass -File canais\meu-canal-documentario\upload\enviar_lote.ps1 -Pasta "<pasta publicado>" -Arquivos "a.mp4,b.mp4"` com o Chrome do Studio na frente e **sem chamar a extensão até ele terminar**. Ele fecha a barra (Cancelar), abre Criar → Enviar vídeos, clica em Selecionar arquivos e escolhe os arquivos (vários de uma vez). Os vídeos ficam como **rascunho**; espere o envio acabar (painel "Enviando x de y") e preencha cada um pela extensão em Conteúdo → **Editar rascunho** ou pelo lápis de cada vídeo no painel de envios (passo 7). Não feche a aba que está enviando. **(corrigido em 13/11)** O script ativa sozinho a aba do Studio **do grupo do Claude** (nome com "parte do grupo"); nunca use uma aba do Studio do usuário (o Chrome restaura várias). Abra o Studio pela extensão (tabs_context + navigate) ANTES de rodar o script. **(corrigido em 14/11)** Navegue essa aba direto para `https://studio.youtube.com/channel/<ID_DO_SEU_CANAL>/videos/upload?d=ud` (o diálogo "Enviar vídeos" já abre): pelo caminho Criar → Enviar vídeos o script falhou 3 vezes em 14/11. Para conferir o navegador sem `onThisComputer`: compare `connectedAt` com a hora em que o Chrome local abriu (`Get-Process chrome | Sort StartTime`) e procure pela acessibilidade do Windows a aba "parte do grupo" depois do navigate. **Hora do Programar:** clique simples no campo, ctrl+a, digite, **Tab** (Enter escolhe 00:00 da lista) e confira data/hora/(GMT-0300) com zoom.

**1-b. (antigo, só se o enviar_lote falhar) janela Abrir com abrir_arquivo.ps1** (testado em 11/11 com o S2 de Pompeia; o arquivo sobe inteiro, em segundos):
   - abra o diálogo "Enviar vídeos" (passo 2) e **deixe a aba do Studio ativa e visível** no Chrome deste PC;
   - rode `powershell -NoProfile -ExecutionPolicy Bypass -File canais\meu-canal-documentario\upload\abrir_arquivo.ps1 -Arquivo "<caminho completo do .mp4>"`;
   - o script acha o botão "Selecionar arquivos" pela acessibilidade do Windows e dá um **clique real de mouse** (o clique da extensão não abre a janela);
   - depois digita o caminho na janela "Abrir" (Alt+N, caminho, Enter);
   - **NÃO desista na primeira tentativa (regra do usuário, 12/11):** o script já tenta 5 vezes sozinho. Se ainda falhar: (a) pegue o centro do botão com `javascript_tool` (getBoundingClientRect do "Selecionar arquivos") e rode de novo com `-X <px> -Y <px>`; (b) recarregue a página de envio, deixe a aba do Studio ativa e rode outra vez. Só depois de **pelo menos 3 rodadas inteiras falharem** (15 cliques) use os pedaços, e registre o erro em LICOES.

**1-reserva. Pedaços (só depois de 3 rodadas inteiras da janela Abrir falharem).** O `file_upload` aceita no máximo 10 MB por chamada:
   - rode `python canais\meu-canal-documentario\upload\partir.py <video.mp4> <scratchpad>\partes`;
   - anote o `hash-inicio`;
   - siga os passos 3 a 6.

**2. Abrir o envio:** navegue para `https://studio.youtube.com/channel/<ID_DO_SEU_CANAL>/videos/upload?d=ud`. Abre o diálogo "Enviar vídeos".

**3. (reserva) Criar o receptor de pedaços** com `javascript_tool`:
```js
const i=document.createElement('input'); i.type='file'; i.id='cc_parte'; i.setAttribute('aria-label','cc parte');
i.style.cssText='position:fixed;top:0;left:0;width:10px;height:10px;opacity:0.01;z-index:99999';
window.__ccPartes=[]; i.addEventListener('change',()=>{for(const f of i.files) window.__ccPartes.push(f); i.value='';});
document.body.appendChild(i);
```
Depois rode `find` com "cc parte file input" para pegar o `ref`.

**4. Mandar os pedaços:** use **uma chamada de `file_upload` por pedaço**, fora do `browser_batch`, porque o limite de 10 MB soma o lote inteiro.

**5. Remontar e conferir:**
```js
const m=new Map(window.__ccPartes.map(f=>[f.name,f])); const ps=[...m.keys()].sort().map(k=>m.get(k));
const blob=new Blob(ps,{type:'video/mp4'}); const h=await crypto.subtle.digest('SHA-256',await blob.arrayBuffer());
'partes '+ps.length+' tam '+blob.size+' hash-inicio '+[...new Uint8Array(h)].slice(0,6).map(b=>b.toString(16).padStart(2,'0')).join('')
```
O tamanho e o `hash-inicio` têm de ser iguais aos do `partir.py`. Se faltar pedaço, mande só o que falta e confira de novo. Para o longo (~400 MB), o hash pesa: confira só o tamanho e o número de partes.

**6. Entregar ao Studio** (troque NOME pelo nome real do arquivo, ex. `krakatoa-short-S1.mp4`):
```js
const m=new Map(window.__ccPartes.map(f=>[f.name,f])); const ps=[...m.keys()].sort().map(k=>m.get(k));
const f=new File(ps,'NOME',{type:'video/mp4'}); const dt=new DataTransfer(); dt.items.add(f);
const inp=document.querySelector('input[type=file][name=Filedata]'); inp.files=dt.files;
inp.dispatchEvent(new Event('change',{bubbles:true})); 'ok '+f.size
```
Espere a tela de Detalhes abrir. **No primeiro envio real, confirme por print que o upload começou.** Se não começar, registre a lição e avise o usuário.

**7. Detalhes** (use os textos de `<tema>.json`, iguais aos de antes). **Cuidados:** use os `ref` do `find` para título e descrição, não coordenadas, porque o layout do Short muda com as sugestões de hashtag. **Nunca aperte Esc**: ele fecha o diálogo e o vídeo vira rascunho; se virar, abra em Conteúdo → "Editar rascunho". A thumb tem de estar no scratchpad para o `file_upload` (copie antes). O "Conteúdo alterado" agora se chama **"Uso de IA" → "Sim, a IA foi usada"**:
   - **Título:** limpe o campo com ctrl+a e digite.
   - **Descrição:** gancho, fontes e pergunta. Nos Shorts, troque `{LONGO_URL}` pelo link do longo, por isso o longo vai **primeiro**. **Nunca** escreva aviso de IA, de voz sintética ou "checado".
   - **Thumbnail (só o longo):** use `file_upload` direto no input de miniatura. A thumb tem menos de 10 MB.
   - **Público:** "Não, não é conteúdo para crianças".
   - **Mostrar mais:**
     - em "Conteúdo alterado", marque **Sim**; essa é a marcação sintética, a única permitida;
     - tags;
     - categoria Educação.
   - Avance com "Próxima" até a tela Visibilidade.

**8. Visibilidade:** escolha **Programar**, com data e hora de **Brasília** (as do ESTADO.md: longo no sábado às 13h; Shorts no domingo às 14h, na terça às 17h e na quinta às 17h). Clique em **Programar**.

**9. Conferir:**
   - na lista Conteúdo, o vídeo deve aparecer como "Programado" na data certa;
   - grave o id (vem do link do vídeo) em `upload\enviados.json`, no tema;
   - remova o `cc_parte`, apague a pasta `partes` e feche a aba.

**10. Ordem:** longo → thumb → S1 → S2 → S3. Antes de cada envio, leia o uso (`get_usage`): um longo de 400 MB tem ~45 pedaços.

**API (só leitura):** `upload_youtube.py canal`, `relatorio` e `videos.list` continuam valendo para conferir. Os comandos `enviar` e `thumb` estão **aposentados**.

### 2-old. (APOSENTADO em 11/11/2026, não usar para enviar) YouTube Data API: envio por script
**Script:** `canais\meu-canal-documentario\upload\upload_youtube.py`. Rode **sem `-I`**, porque as bibliotecas Google estão no site do usuário.

**Credenciais:** ficam em `<PASTA_DO_PROJETO>\\_base\\chaves\`: `client_secret.json` e `youtube-token.json`. Nunca imprima nem copie.

1. Rode `python upload_youtube.py canal`. A saída deve ser "Meu Canal Documentário @seucanal". Se for outro canal, **pare**.
2. Copie o `pompeia.json` como modelo de `<tema>.json`.
   - A descrição tem gancho, fontes e uma pergunta para os comentários. **Nunca** escreva nela aviso de IA, de voz sintética ou "tudo foi checado".
   - "publicar_em" fica em UTC, nos horários de `canais\meu-canal-documentario\esteira\ESTADO.md`.
3. Rode `python upload_youtube.py mostrar <tema>.json` e confira os 4 itens. Todos devem aparecer como "existe".
4. Envie com `enviar <tema>.json longo`, depois S1, S2 e S3. Os Shorts usam o link do longo, por isso ele vai **primeiro**.
5. Rode `thumb <tema>.json longo` se a thumbnail não entrou junto com o envio.
6. Rode `relatorio` ou faça um `videos.list` e confira `privacyStatus=private` e `publishAt` em cada vídeo.

**Limites conhecidos:**
- A permissão atual não deixa editar um vídeo depois do envio (título, descrição, data). Para mudar, peça ao usuário no Studio ou reautorize com o escopo `youtube`.
- A API não troca a capa de Shorts.
- Projeto do Google Cloud sem auditoria só envia como privado, e o agendamento funciona.
- A cota é de 10.000 unidades por dia: cada envio custa ~1.600 e cada busca 100.

## 3. YouTube Analytics API (métricas)
- Rode `python upload_youtube.py relatorio <início> <fim>`. Ele ignora chaves de enviados.json que começam com `_` (arquivo de apagados; corrigido em 12/11).
- Os dados chegam com 1 a 2 dias de atraso. Sem dados, apenas registre e não invente números.
- Impressões e CTR **não** vêm pela API (dá erro 400): ficam em Studio → Analytics → Alcance, por print do usuário.

## 4. YouTube Studio (envio: veja a seção 2; o resto, o usuário mexe e você orienta)
- **Agendar um vídeo já enviado:** Detalhes → Visibilidade → Programar → data, hora e fuso de Brasília → Concluído → Salvar.
- **Branding:** Personalizar o canal → Branding. A foto e a capa ficam em `marca\`.
- **Capa de Short:** só pelo app do YouTube no celular, em Editar → Capa.
- **Thumbnail personalizada:** exige o canal verificado em youtube.com/verify (já feito em 06/11).

## 5. Google Cloud / OAuth (só o usuário mexe; você orienta)
- **Projeto:** "Meu Canal Documentário". Público: Externo, em teste. Usuário de teste: a conta do canal.
- **Erro 403 access_denied:** falta adicionar a conta em Público-alvo → Usuários de teste.
- **Novo escopo ou token expirado:** mande o token antigo para a Lixeira e rode `python upload_youtube.py auth`. O navegador abre e o usuário aceita.

## 6. yt-dlp (estrutura dos outliers)
- Comando: `yt-dlp --skip-download --write-auto-subs --sub-langs en-orig --sub-format vtt <url>`.
- Peça **um idioma por vez**: com vários juntos, dá HTTP 429.

## 7. Pixabay e Pinterest (recursos)
- **Pixabay:** a API não tem áudio. Trilhas baixam pelo site no Chrome, sem login. Os efeitos sonoros não baixam desse jeito: use `npx hyperframes media-use resolve --type sfx`.
- **Pinterest:** baixe a pasta `recurso-reels` com o gallery-dl (comando em PROCESSO.md). Use só como base de teste, nunca em vídeo monetizado.

---

## Protocolo de erro (obrigatório)
Quando qualquer passo falhar:
1. **Pare** e leia a mensagem de erro inteira ou o screenshot. Não repita o mesmo comando igualzinho.
2. **Procure** o sintoma em `LICOES-APRENDIDAS.md`. Se já houver solução, aplique.
3. Se for novo:
   - descubra a causa;
   - corrija;
   - teste de novo até funcionar.
4. **Grave a lição** em `LICOES-APRENDIDAS.md` com data, app, sintoma, causa, correção e regra nova.
5. **Atualize o passo** deste manual (ou do script) para o erro não acontecer de novo e marque "(corrigido em DD/MM)".
6. Se a correção mudar um script, como `upload_youtube.py`, `build_short.py` ou `build_longo2.py`, copie a nova versão também para a skill (`~\.claude\skills\youtube-canal-automatizado\scripts\` e `Canal-Dark\_base\skill\...`).
7. Se não der para resolver em 2 tentativas, pare a etapa, registre em `canais\meu-canal-documentario\esteira\ESTADO.md` e avise o usuário.

**Vídeo relacionado nos Shorts (14/11/2026, autorizado pelo usuário):** depois que o longo do episódio ficar PÚBLICO (o seletor só lista vídeos públicos), em cada Short do episódio: Studio → /video/<ID>/edit → botão "Vídeo relacionado" (find) → cartão do longo → Salvar → recarregar e conferir com zoom. Conta já verificada (verificação única feita em 14/11).

**Comentário fixado nos Shorts (14/11/2026, autorizado pelo usuário; TESTADO em 15/11):** refs pelo `find`: "Ver comentários" → textbox "Adicione um comentário..." → botão "Comentar" → "Menu de ações" → menuitem "Fixar no topo" → diálogo "Fixar este comentário no topo?" botão "Fixar no topo"; conferir com `find` "Fixado por" após recarregar. só em Short PÚBLICO. Abrir https://www.youtube.com/shorts/<ID> no Chrome deste PC → `find` "Menu da conta" → clicar e ler o nome no topo do menu (corrigido em 15/11: o youtube.com estava no canal pessoal, não no Meu Canal Documentário; se não for Meu Canal Documentário: no mesmo menu, Mudar de conta → Meu Canal Documentário, recarregar e conferir; sem a opção ou pedindo senha, parar) → painel de comentários → conferir o avatar/nome de quem comenta = Meu Canal Documentário (outro canal: parar) → caixa "Adicione um comentário" (find) → texto com o link do longo → Comentar → ⋮ do comentário → Fixar → confirmar → recarregar e conferir "Fixado por Meu Canal Documentário". Se o Studio/YouTube abrir em outro canal da conta: trocar pelo seletor de contas (autorizado em 15/11); nunca digitar senha nem entrar em outra conta Google.
