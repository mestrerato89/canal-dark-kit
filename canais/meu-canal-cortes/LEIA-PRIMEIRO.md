# Meu Canal de Cortes: estado e procedimentos

> Troque "Meu Canal de Cortes" pelo nome do seu canal. Anote aqui o estado do canal, os criadores escolhidos e o que você aprender. Seja curto: este arquivo é lido em toda rotina.

## Estado
- Canal YouTube: (nome, @handle, ID: preencher)
- Conta TikTok: (@handle: preencher)
- Nicho / jogo / tema: (preencher)
- Idioma: (preencher)

## Criadores (fontes dos cortes)
| Criador | Canal (URL) | Permite cortes? | Facecam no cams.json? |
|---|---|---|---|
| (exemplo) | https://www.youtube.com/@exemplo | sim, política pública | não |

## Ferramentas (pasta `ferramentas/`, use o python do estúdio)
| Ferramenta | O que faz |
|---|---|
| `picos.py` | Lê o áudio de uma live longa e acha os picos (risada, grito, fala rápida). Gera os candidatos da fila. |
| `janelas.py` | Baixa SÓ as janelas boas via HLS, sem baixar a live inteira, e gera 3 quadros de cada uma. |
| `cortar.py` | Monta o corte 9:16 empilhado com manchete e legenda. Configurado por `--cam x,y,w,h` e `--hook`. |
| `fazer.py` | Faz UM corte pronto da fila: render, `meta.json`, `fontes.csv` e checagem. Saída em `cortes/fila/prontos/`. |
| `dinamico.py` | Formato DINÂMICO (opinião + gameplay, 45 a 65 s). |
| `checar.py` | Porta automática. Se falhar, não posta. |

Para medir resultados: `python upload/leitura.py listar` e `python upload/leitura.py relatorio`. É só leitura e usa `_base/chaves`.

## Padrão visual (já está no código)
- **Layout empilhado 9:16:**
  - Facecam do criador em cima (700 px) e gameplay embaixo (1000 px).
  - A facecam de cada criador fica em `ferramentas/cams.json`, como `[x, y, w, h]` em fração do quadro.
  - Criador novo: olhe um quadro da live, meça a facecam e adicione no `cams.json`.
- **Manchete na tela** (`--hook`):
  - Aparece só nos 5 primeiros segundos, no meio da tela.
  - Em MAIÚSCULAS, cada linha numa caixa branca com barra vermelha.
  - Conte a SITUAÇÃO como mini-história, em 8 a 16 palavras: contexto, quem e o que aconteceu.
  - Nada inventado.
- **Legenda:** amarela com contorno preto, Arial Black 80, blocos de até 4 palavras sincronizados.
- **Duração:** 7 a 45 s. Fala começando em 0,0 s. Título com 50 a 60 caracteres. 3 hashtags.

## Métodos de pauta
1. **Live do criador:**
   1. Baixe só o áudio (`yt-dlp -f worstaudio`) e rode `picos.py`.
   2. Registre os candidatos em `cortes/fila/<id>.json`.
   3. Baixe as janelas boas com `janelas.py`.
2. **Short vencedor:**
   1. Pela API, ache Shorts do nicho com muitas views por hora nos últimos 7 dias.
   2. Encontre o vídeo ou live LONGO original.
   3. Faça o SEU corte do mesmo momento, com outro enquadramento, gancho e legenda. Nunca reenvie o Short de outra pessoa.
3. **Dinâmico:**
   1. Pegue um vídeo de opinião do criador e cubra com gameplay do mesmo criador, usando `dinamico.py`.
   2. Use o rasgo de papel só na virada de assunto.

## Procedimento: agendar Short no YouTube Studio (navegador com Claude in Chrome)
1. Abra `studio.youtube.com`, vá ao seu canal e clique em Criar > Enviar vídeos.
2. Use `find` no `file input` e `file_upload` para enviar o mp4.
   - O limite por chamada é ~10 MB. Recodifique com `-crf 23 -maxrate 1700k` se precisar.
3. Preencha:
   - Título em `#title-textarea #textbox` e descrição em `#description-textarea #textbox`, com `execCommand('insertText')`.
   - Marque "Não é conteúdo para crianças".
   - Clique em Próximo 3 vezes.
4. Em Visibilidade, abra "Programar" e escolha data e hora. Clique em Programar.
   - **Nunca aperte Esc no diálogo de envio.**
5. Atenção ao limite: ~14 envios por dia por canal. Envios apagados também contam.

## Procedimento: agendar no TikTok Studio
1. Abra `https://www.tiktok.com/tiktokstudio/upload`.
2. Use `find` no `file input` e `file_upload` (mp4 de até ~10 MB). Se aparecer o pop-up de verificações automáticas, clique em Cancelar.
3. Na descrição, clique, aperte ctrl+a e digite: título, "Corte de <criador>" e as hashtags.
4. Espere as "Verificações" terminarem. Enquanto carregam, o botão fica rosa com um ícone girando.
5. Marque "Programar" (pop-up Permitir). Para escolher a hora, abra o seletor e clique via JS em `.TimePicker__column` 0 (hora) e 1 (minuto), nos itens `.TimePicker__item`.
6. Clique em Agendar e depois em "Publicar agora" no aviso de verificação. Isso não publica na hora, só confirma o agendamento.

## Aprendizados (o que rende)
- (anote: criador, gancho, horário, duração, views 12 h / 24 h / 72 h; teste uma coisa por vez)
