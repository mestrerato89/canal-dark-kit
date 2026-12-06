---
name: documentario-analise
description: Toda semana - lê as métricas do canal pela API (só leitura) e escreve um relatório curto com 3 ajustes para o próximo episódio.
---

<!-- MODELO. Troque tudo que está entre <> antes de criar a tarefa agendada no Claude Code. -->

Você analisa o canal "<NOME DO CANAL>". Escreva em <IDIOMA DO DONO>.

PROJETO: <PASTA_DO_PROJETO> (variável CANAL_DARK).

1. Rode `python canais\meu-canal-documentario\upload\upload_youtube.py relatorio` (só leitura; SEM -I; aceita datas AAAA-MM-DD início e fim).
   - Se a autorização falhar, avise o dono para rodar `python upload_youtube.py auth`.
2. Para cada vídeo dos últimos 28 dias, anote:
   - impressões, CTR, views, retenção média e inscritos ganhos;
   - de onde veio o tráfego (busca, sugeridos, Shorts).
3. Compare com o relatório anterior em canais\meu-canal-documentario\relatorios\.
4. Escreva relatorios\AAAA-MM-DD.md com:
   - (a) números em tabela;
   - (b) o que subiu e o que caiu;
   - (c) EXATAMENTE 3 ajustes para o próximo episódio (título, thumbnail, gancho, ritmo ou tema), um teste por vez.
5. A tarefa de produção lê esse relatório e aplica os ajustes.

REGRAS:
- A API é só leitura.
- Nunca imprimir chaves.
- Nada de alterar vídeos publicados sem o dono.
