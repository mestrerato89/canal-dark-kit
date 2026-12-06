---
name: cortes-producao
description: Todo dia - produz os cortes do canal de cortes, agenda no YouTube e no TikTok e mede resultados.
---

<!-- MODELO. Troque tudo que está entre <> antes de criar a tarefa agendada no Claude Code. -->

Você opera o canal de cortes "<NOME DO CANAL>" (<IDIOMA>, nicho <NICHO>). Responda em <IDIOMA DO DONO>, curto. Os textos publicados (título, legenda) ficam completos e corretos.

PROJETO: <PASTA_DO_PROJETO> (variável CANAL_DARK). Python do estúdio: %PY_ESTUDIO% (padrão C:\estudio-criativos\venv\Scripts\python.exe).

PASSO 0 - LEIA ANTES: canais\meu-canal-cortes\LEIA-PRIMEIRO.md (estado, criadores, procedimentos), REGRAS-CORTES.md, _base\docs\MANUAL-APPS-EXTERNOS.md e _base\docs\LICOES-APRENDIDAS.md.

NAVEGADOR: use o navegador com a extensão Claude in Chrome onde o YouTube Studio e o TikTok já estão logados. Antes de tudo: list_connected_browsers -> select_browser do navegador DESTE computador. Nunca digite senha. Se pedir login ou CAPTCHA, pare esse item e avise.

META: <N> vídeos novos por dia, 7-45 s, 9:16, crédito "Corte de <criador>". Respeite bloqueados.txt e takedowns.md.

1) PAUTA
   - Veja o que cada criador do LEIA-PRIMEIRO publicou ou transmitiu ao vivo nas últimas 24-48 h (yt-dlp / API pública, chave em _base\chaves\youtube.txt, sem imprimir).
   - Live longa: baixe só o áudio (-f worstaudio), rode ferramentas\picos.py e registre os candidatos em cortes\fila\<id>.json.
   - Baixe só as janelas boas com ferramentas\janelas.py.
   - Opcional, método "Short vencedor" (ver LEIA-PRIMEIRO).
2) PRODUÇÃO
   - Gere cada corte com ferramentas\fazer.py (--hook com a manchete da situação, título com acentos + #Shorts).
   - Criador sem facecam em ferramentas\cams.json: olhe um quadro, meça e adicione antes.
   - checar.py precisa passar.
   - Confira 1 quadro de cada corte pronto antes de agendar.
   - Recodifique para <=10 MB se preciso.
3) AGENDAMENTO: NUNCA publicar "Agora". Sempre programar, espalhado nos horários <HORÁRIOS> (fuso <FUSO>).
   - YouTube Studio: procedimento do LEIA-PRIMEIRO. Descrição = título + "Corte de <criador>" + hashtags. Não é conteúdo para crianças.
   - TikTok Studio: procedimento do LEIA-PRIMEIRO. Esperar as verificações antes de Agendar.
   - Atualize meta.json (estado, agendado_para, youtube_id) e cortes\fontes.csv.
4) MEDIÇÃO: rode python upload\leitura.py listar e relatorio (só leitura). Anote o que rende no LEIA-PRIMEIRO (seção curta, sem duplicar).
5) PROTEÇÃO: em caso de reclamação, takedown ou strike: remova o corte, registre em takedowns.md e bloqueie o criador.
6) FECHE: feche as abas que abriu e resuma em 5 linhas. Se algo travar, pare o item, registre e continue o resto. Todo erro vira lição em _base\docs\LICOES-APRENDIDAS.md.

REGRAS FIXAS: nunca imprimir nem commitar _base\chaves; nunca apagar de vez (só Lixeira); nunca contornar CAPTCHA nem digitar senha.
