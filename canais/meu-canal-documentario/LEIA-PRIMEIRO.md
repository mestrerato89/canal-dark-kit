# Meu Canal Documentário: estado

> Troque pelo nome do seu canal. Este arquivo é lido em toda rotina, então mantenha-o curto.

## Canal
- Nome, @handle e ID do canal: (preencher)
- Idioma dos vídeos: (preencher)
- Fórmula em 1 linha: (ex.: "as últimas horas de um evento histórico, hora a hora, com relógio na tela")
- Bíblia: `biblia-canal.md`. Estado da esteira: `esteira/ESTADO.md`. Pauta: `esteira/PAUTA.md`.

## Episódios
| EP | Tema | Etapa | Agendado para |
|---|---|---|---|
| ep01 | (tema) | pauta | - |

## Organização
- Cada episódio fica em `episodios/epNN-<tema>/`, com três partes:
  - os roteiros na raiz;
  - `producao/` com áudio, imagens e projetos;
  - `publicado/` só com os finais.
- No fim de cada etapa, mande as sobras para a Lixeira. Nunca apague de vez.
- Envio: `upload/upload_youtube.py`. Ele lê `_base/chaves` e grava os IDs em `upload/enviados.json`.

## PRÓXIMO PASSO
- (a rotina atualiza aqui)
