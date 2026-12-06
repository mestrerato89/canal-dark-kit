# Kit Canal Dark: automação de canais de YouTube e TikTok com o Claude Code

Pasta pronta para operar dois tipos de canal sem aparecer, com uma IA (Claude Code) fazendo o trabalho pesado e você aprovando o que é irreversível:

- **Canal de cortes** (`canais/meu-canal-cortes/`): cortes curtos de lives, com layout empilhado, manchete e legenda. Agenda no YouTube Shorts e no TikTok.
- **Canal documentário** (`canais/meu-canal-documentario/`): vídeos longos com Shorts, com pesquisa de nicho, roteiro checado, voz local, imagens, montagem e agendamento.

> **Jeito mais rápido:** instale só o Claude Code (item 2) e cole o conteúdo de `PROMPT-PRIMEIRA-INSTALACAO.md` no chat. O Claude instala e confere o resto com você, passo a passo.

---

## 1. Requisitos da máquina
- **Windows 10 ou 11.** Os comandos são do PowerShell.
- **16 GB de RAM** e **~20 GB livres** em disco, para modelos, downloads e renders.
- **GPU NVIDIA é recomendada.** O Whisper e o encode de vídeo usam a GPU. Sem GPU tudo funciona, só fica mais lento.
- **Chrome ou Brave** com a extensão **Claude in Chrome**, logado nas contas dos seus canais.

## 2. Programas para instalar

| Programa | Versão testada | Onde baixar |
|---|---|---|
| Claude Code (app Claude para desktop ou CLI) | atual | https://claude.com/claude-code |
| Extensão Claude in Chrome | atual | Chrome Web Store: "Claude in Chrome" |
| Git | 2.5x | https://git-scm.com/download/win |
| Python | **3.12** | https://www.python.org/downloads/ (marque "Add python.exe to PATH") |
| Node.js | 24 LTS | https://nodejs.org |
| FFmpeg (build full) | 8.x | `winget install Gyan.FFmpeg` ou https://www.gyan.dev/ffmpeg/builds/ |
| Driver NVIDIA | atual | https://www.nvidia.com/Download/index.aspx |
| GitHub CLI (`gh`), opcional | 2.x | https://cli.github.com |

Para conferir no PowerShell:
```powershell
git --version; python --version; node -v; ffmpeg -version; nvidia-smi -L
```

## 3. Ambiente Python do estúdio (venv)
O venv fica fora do projeto, em `C:\estudio-criativos\venv`. Se usar outro lugar, defina a variável `PY_ESTUDIO` com o caminho do `python.exe`.

```powershell
New-Item -ItemType Directory -Force C:\estudio-criativos | Out-Null
python -m venv C:\estudio-criativos\venv
$py = "C:\estudio-criativos\venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install faster-whisper
& $py -m pip install numpy scipy pillow requests
& $py -m pip install opencv-python
& $py -m pip install yt-dlp gallery-dl
& $py -m pip install "scenedetect[opencv]" auto-editor
& $py -m pip install "rembg[cpu,cli]"
```
Instale um pacote por vez, assim fica mais fácil achar um conflito de versões.

Alguns pacotes vão no **Python do sistema**, não no venv:
- a voz Kokoro;
- as bibliotecas do Google usadas pelos scripts de leitura e envio.

```powershell
python -m pip install kokoro soundfile numpy
python -m pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
```
- Kokoro: https://github.com/hexgrad/kokoro. Vozes boas em inglês: `am_michael` e `bm_george`.
- Os modelos Whisper `small` e rembg `u2net` (~1 GB) baixam sozinhos na primeira execução.

A lista completa também está em `requirements.txt`.

## 4. Fontes do título dos cortes
O título na tela dos cortes usa **Montserrat**, uma fonte livre com licença SIL OFL. Baixe para `canais/meu-canal-cortes/ferramentas/fontes/`:
```powershell
$d = "canais\meu-canal-cortes\ferramentas\fontes"
foreach ($n in "Montserrat-Bold.ttf","Montserrat-Black.ttf") { Invoke-WebRequest "https://raw.githubusercontent.com/JulietaUla/Montserrat/master/fonts/ttf/$n" -OutFile "$d\$n" }
```
A legenda usa **Arial Black**, que já vem no Windows.

## 5. Skills do Claude Code
As skills ficam em `%USERPROFILE%\.claude\skills\`.

| Skill | Para quê | Como instalar |
|---|---|---|
| **`youtube-canal-automatizado`** (obrigatória) | Processo inteiro: pesquisa de nicho, bíblia, roteiro, checagem, voz, legenda, imagens, montagem, upload e analytics | Copie `_base\skill\youtube-canal-automatizado` deste kit para `%USERPROFILE%\.claude\skills\` |
| `hyperframes` e afins (recomendada) | Montagem de vídeo em HTML, com blocos prontos de títulos, transições e legendas | `npx skills add heygen-com/hyperframes --all --agent claude-code --global --yes` |
| `remotion-*` (opcional) | Montagem de vídeo em React | `npx skills add remotion-dev/skills --agent claude-code --global --yes` |
| `skill-creator` | Criar e ajustar skills | Já vem no Claude |
| `chrome-browser` | Operar o navegador logado (Studio, TikTok) | Já vem no Claude e funciona com a extensão Claude in Chrome |

Copiar a skill principal:
```powershell
Copy-Item -Recurse -Force "_base\skill\youtube-canal-automatizado" "$env:USERPROFILE\.claude\skills\"
```

## 6. Variável do projeto
Os scripts acham a pasta do projeto sozinhos. Para garantir, defina uma vez:
```powershell
[Environment]::SetEnvironmentVariable("CANAL_DARK", (Get-Location).Path, "User")
```
Rode esse comando dentro da pasta do kit.

## 7. Contas e chaves (só você faz; a IA orienta)
Tudo vai em `_base\chaves\`. Essa pasta está no `.gitignore` e **nunca** sobe para o Git nem deve ser enviada a ninguém.

1. **Google Cloud** (https://console.cloud.google.com):
   1. Crie um projeto e ative a **YouTube Data API v3** e a **YouTube Analytics API**.
   2. **Chave de API:** salve só a chave, em uma linha, em `_base\chaves\youtube.txt`.
   3. **OAuth:** crie um ID do cliente do tipo "App para computador". Baixe e salve como `_base\chaves\client_secret.json`. Na tela de consentimento, adicione o seu e-mail como usuário de teste.
   4. Autorize uma vez por canal:
      - `python canais\meu-canal-documentario\upload\upload_youtube.py auth`
      - `python canais\meu-canal-cortes\upload\leitura.py auth`

   Em modo de teste, o token vence em ~7 dias. Quando pedir, rode `auth` de novo.
2. **Postagem:** é feita pelo **YouTube Studio** e pelo **TikTok Studio**, no navegador com a extensão. A API serve só para ler métricas.
   - Faça login nas contas no navegador.
   - A IA **nunca** digita senha nem resolve CAPTCHA.
3. **Imagens de IA (canal documentário):** use a ferramenta que preferir. O manual documenta o Google Flow, com conta própria logada no navegador.

Passo a passo detalhado: `_base\docs\MANUAL-APPS-EXTERNOS.md`.

## 8. Teste de sanidade
```powershell
$py = "C:\estudio-criativos\venv\Scripts\python.exe"
& $py -X utf8 canais\meu-canal-cortes\ferramentas\checar.py --help
& "C:\estudio-criativos\venv\Scripts\yt-dlp.exe" --version
ffmpeg -hide_banner -encoders | Select-String h264_nvenc
```
Se o `h264_nvenc` não aparecer, o encode usa a CPU (`libx264`). Funciona, só demora mais.

## 9. Piloto automático (tarefas agendadas)
Os modelos das rotinas ficam em `_base\tarefas-agendadas\<nome>\SKILL.md`. Preencha os campos `<...>` e crie cada uma no Claude Code, em Tarefas agendadas.

| Tarefa | Sugestão de horário | O que faz |
|---|---|---|
| `cortes-producao` | todo dia, de manhã | Pauta, corta, checa, agenda no YouTube e no TikTok e mede |
| `documentario-producao` | todo dia | Avança o próximo episódio, etapa por etapa |
| `documentario-analise` | 1 a 2 vezes por semana | Relatório de métricas com 3 ajustes |

Comece **com aprovação** (`Modo: COM APROVAÇÃO` em `esteira/ESTADO.md`). Só passe para autônomo quando confiar no resultado.

## 10. Ordem de leitura
1. Este arquivo.
2. `_base\docs\PROCESSO.md`, `MANUAL-APPS-EXTERNOS.md` e `LICOES-APRENDIDAS.md`. As lições são erros reais que não podem se repetir.
3. O `LEIA-PRIMEIRO.md` do canal em que você vai trabalhar e, no de cortes, `REGRAS-CORTES.md`.

## 11. Regras de ouro
- Fatos checados antes de gerar voz, imagem ou vídeo.
- Tudo é **agendado**. Nunca publique "Agora" sem revisar.
- Sem aviso de IA na descrição. Use só o campo de conteúdo alterado ou sintético do YouTube.
- Nunca imprimir, colar ou commitar chaves. Nunca digitar senha. Nunca contornar CAPTCHA.
- Apagar, nunca: mande para a Lixeira.
- Todo erro novo vira lição em `LICOES-APRENDIDAS.md`.
- Cortes: crédito sempre, respeite quem proíbe cortes e tire do ar no mesmo dia se pedirem.
