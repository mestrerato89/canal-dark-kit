# Linguagem visual e roteiro de edição (vídeo longo)

## Por que existe
O vídeo longo v1 do Pompeia (04/11/2026) usava 8 moldes do Costco girando em ciclo e 26 imagens para 224 cenas. O usuário reprovou: "ficou com elementos repetitivos… previsível e não faz grudar visualmente". Depois acrescentou mais duas regras:
- "você deve se adaptar ao nicho, estilo de vídeo e roteiro";
- "tudo isso precisa estar detalhado no roteiro, para que na criação do vídeo não haja nenhum erro e não fuja do roteiro".

## Princípio
**A referência dá a gramática; o nicho e a fala dão o vocabulário.**
- A referência entra com ritmo (cenas de 0,8 a 3 s, com respiros), câmera, entradas de texto e transições.
- Os objetos, as texturas e as cores vêm do tema e do que está sendo dito naquele trecho.
- Elemento de outro nicho destoa. Ícones pixel art, faixas rosa e verde e caderno verde-água não cabem num canal sombrio de história.

Traduções usadas no canal "O último dia" (Pompeia):

| Recurso da referência | Tradução |
|---|---|
| Costco: estúdio com cartão, objeto na frente do texto 3D, etiqueta amarela, tela preta | Base, mas no máximo ~35% das cenas |
| Stripe: matéria de jornal | Carta de Plínio em papiro ou tábua de cera, com título em latim |
| Stripe: nome gigante atrás da pessoa | Nome gravado em pedra atrás do personagem |
| Stripe: números rolando | Numerais romanos das horas (abertura de capítulo) |
| Stripe: caixa de seleção / tarja branca | Sobre manuscrito ou foto desfocada |
| Cérebro: elemento sobre a cabeça | Busto romano com a nuvem da erupção saindo da cabeça |
| Cérebro: trilha com círculos | Mapa da baía (rota, vento, distância), assinatura recorrente |
| Cérebro: texto acendendo | Fundo vinho, palavras acendendo cinza→branco |

## Cada episódio, antes de montar
1. **Paleta por capítulo:** a cor acompanha a história (manhã ocre, chuva de pedras cinza, noite vinho e preto, onda brasa…).
2. **Assinaturas recorrentes:** de 2 a 3 elementos que voltam ao longo do vídeo (mapa, cartas, relógio no canto). Dão continuidade sem repetir cena.
3. **Respeito:** nos trechos de morte, use `silencio`, `respiro` e `escurecer`, sem som de impacto e sem nada chamativo.
4. **Roteiro de edição:** uma linha por cena, com estas colunas:

   | coluna | o que vai |
   |---|---|
   | começa em | as primeiras palavras da fala onde a cena começa |
   | molde | um dos moldes da tabela abaixo |
   | parâmetros | `img=`, `obj=`, `pers=`, `cor=`, `chave=a,b` (palavras em destaque, separadas por vírgula; `|` quebra a tabela) |
   | texto na tela | `fala`, `"TEXTO / linha 2 com *destaque*"` ou `—` |
   | transição | ver lista abaixo |
   | som | ver lista abaixo |

   - **Transições:** `corte`, `flash`, `chicote`, `tremor`, `cinza`, `queimar`, `zoom`, `escurecer`.
   - **Sons:** `whoosh`, `impacto`, `clique`, `pedras`, `—`.
   - No fim do roteiro, liste os recursos novos com os prompts do Flow: N (cenas), T (texturas vistas de cima), P (personagens de costas, fundo liso) e O (objetos, fundo liso).
5. **Regras de variedade:**
   - o mesmo molde não pode aparecer em 2 cenas seguidas, nem mais de 2 vezes em 6;
   - a mesma imagem só volta depois de 8 cenas;
   - a mesma transição não pode aparecer em 2 cortes seguidos.

   O validador (`roteiro_edicao.py`) aponta cada quebra; corrija até zerar.

## Assinaturas a mais (04/11/2026)
- **Fecho espelhado:** a cena final usa a mesma imagem ou o mesmo molde da abertura, com o sentido mudado (o pão no forno vira pão carbonizado). No roteiro de edição, marque as duas linhas com `par=abertura` e `par=fecho`.
- **Grade de chão:** toda cena com personagem (`pers=`) ou objeto pousado precisa de `chao=y`, medido na grade, e `escala=`. O personagem não pode flutuar, ficar fora de escala nem atravessar objetos.
- **3D com Three.js:** molde futuro `mapa-3d`, com a câmera sobre o relevo do lugar, 1 a 2 vezes por vídeo (abertura e virada). Ainda não foi implementado: crie quando o primeiro episódio pedir e meça o tempo de render.

## Moldes implementados (`hyperframes\longo\tools\build_longo2.py`)

| Grupo | Moldes |
|---|---|
| Base | `estudio`, `etiqueta`, `objeto`, `preto` (fx: pedras/brasas), `clipe`, `respiro`, `silencio` |
| Documento | `carta` (papiro/cera), `citacao`, `comparar`, `selecao`, `tarja`, `colagem` |
| Pessoa e nome | `inscricao`, `gigante`, `busto-nuvem` |
| Lugar e tempo | `mapa` (pontos/distancia/vento/rota/herculano), `numerais` (capítulo), relógio no canto (automático) |
| Dado | `contador` (também faixa "de–até"), `anel`, `medidor` (com pessoa para escala), `riscado` |
| Atmosfera | `escurecer`, `porta` (pomes subindo), `vista-cima` (textura + balão), `acender`, `flutuantes`, `pinheiro` (desenho de linha) |

Para outro tema, troque o conteúdo e mantenha os moldes. Exemplo: no Titanic, o mapa vira a rota do Atlântico, a carta vira telegrama e o medidor vira a água subindo no casco. Moldes novos só quando o tema pedir.

## Problemas técnicos já resolvidos
- Legenda da fala em tarja (`etiqueta`, `clipe`): cada palavra entra no instante em que é falada e a tarja cresce junto (`tarja_fala`). O usuário reprovou a tarja com a frase inteira digitando em ritmo fixo: "não acompanha o áudio".
- Não anime `letterSpacing`: o lint acusa erro.
- A transição anima o invólucro `#<cena>-tr` e o empurrão de câmera anima `#<cena>-cam`. Dois tweens no mesmo elemento podem gerar quadro preto.
- Texto fixo com várias linhas: cada linha precisa caber inteira, senão uma invade a outra (`content_overlap`).
- Não use `transform` no CSS de um elemento que o GSAP vai escalar; use `tl.set`.
- A duração do áudio da voz é a do próprio `.wav`.
- Flow:
  - a captura de tela trava em projeto grande; leia a página com `get_page_text`;
  - envie o pedido com um clique de verdade em "Iniciar geração";
  - a lista só carrega os cartões visíveis; baixe com "Baixar lote" de cada pedido, rolando a lista;
  - os zips saem na ordem dos cliques.
