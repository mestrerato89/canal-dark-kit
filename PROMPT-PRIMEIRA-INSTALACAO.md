# Prompt de primeira instalação

**Como usar:**
1. Instale o Claude Code: https://claude.com/claude-code.
2. Abra uma sessão **dentro desta pasta**.
3. Copie tudo entre as linhas `=====` e cole no chat.

O Claude faz a instalação com você. Ele para sempre que precisar de algo que só você pode fazer, como login, senha, criar conta ou baixar a chave do Google.

=====

Você vai fazer a primeira instalação deste kit de automação de canais (YouTube + TikTok) no meu computador Windows. A pasta atual é a raiz do projeto. Fale comigo em português do Brasil, de forma curta e clara. Eu posso ser iniciante.

REGRAS DURANTE A INSTALAÇÃO:
- Nunca peça nem digite minhas senhas. Nunca contorne CAPTCHA.
- Login, criação de conta, chave do Google e cliente OAuth são feitos por mim. Você me orienta passo a passo e espera eu dizer "feito".
- Nunca imprima nem leia em voz alta o conteúdo de _base\chaves\.
- Antes de instalar qualquer programa, diga o que é e peça meu ok uma vez para a lista toda.
- Nada de apagar arquivos. Se precisar, mande para a Lixeira.
- Se um passo falhar, descubra a causa, corrija e teste de novo. Anote a lição em _base\docs\LICOES-APRENDIDAS.md.

PASSO 1. Conhecer o kit
Leia LEIA-ME.md, CLAUDE.md e _base\docs\PROCESSO.md. Em 5 linhas, me explique o que o kit faz.

PASSO 2. Perguntas, uma de cada vez
a) Vou usar o canal de cortes, o documentário ou os dois?
b) Para cada canal: nome, nicho/tema, idioma dos vídeos e @ (se já existir).
c) Cortes: quais criadores quero cortar? Lembre-me de preferir quem tem política de cortes pública.
d) Documentário: fórmula do canal em 1 frase. Se eu não souber, ofereça a pesquisa de outliers da skill.
e) Uso Chrome ou Brave com a extensão Claude in Chrome?
f) Tenho placa NVIDIA?

PASSO 3. Diagnóstico
Rode no PowerShell e me mostre o que falta:
  git --version; python --version; node -v; ffmpeg -version; nvidia-smi -L
Confira também se existe C:\estudio-criativos\venv.

PASSO 4. Instalar o que falta (LEIA-ME seções 2 a 4)
- Programas via winget quando possível:
  - Git.Git
  - Python.Python.3.12
  - OpenJS.NodeJS.LTS
  - Gyan.FFmpeg
- Depois de instalar, abra um PowerShell novo para o PATH valer.
- Crie o venv C:\estudio-criativos\venv e instale os pacotes UM POR VEZ, na ordem do LEIA-ME.
- No Python do sistema, instale kokoro, soundfile e numpy, e depois as bibliotecas do Google.
- Baixe as fontes Montserrat para canais\meu-canal-cortes\ferramentas\fontes\.

PASSO 5. Skills
- Copie _base\skill\youtube-canal-automatizado para %USERPROFILE%\.claude\skills\.
- Instale as skills do hyperframes:
  npx skills add heygen-com/hyperframes --all --agent claude-code --global --yes
- Pergunte se quero as do Remotion. Se eu quiser:
  npx skills add remotion-dev/skills --agent claude-code --global --yes
- Avise que as skills novas só aparecem numa sessão nova do Claude.

PASSO 6. Personalizar o projeto
- Defina a variável de usuário CANAL_DARK com o caminho desta pasta.
- Se eu quiser outro nome de pasta para os canais, renomeie:
  - canais\meu-canal-cortes e canais\meu-canal-documentario;
  - também as referências a esses nomes dentro dos .md e das tarefas.
- Preencha com as minhas respostas do passo 2:
  - os LEIA-PRIMEIRO.md;
  - REGRAS-CORTES.md (seção Links);
  - biblia-canal.md (rascunho para eu aprovar);
  - a tabela de criadores.
- Gere avatar e banner provisórios do canal de cortes com: python canais\meu-canal-cortes\marca\gerar_marca.py "NOME DO CANAL".

PASSO 7. Contas e chaves (eu faço, você orienta)
Siga LEIA-ME seção 7 e MANUAL-APPS-EXTERNOS:
1. Projeto no Google Cloud.
2. APIs YouTube Data v3 e YouTube Analytics.
3. Chave de API: eu salvo em _base\chaves\youtube.txt.
4. Cliente OAuth "App para computador": eu salvo em _base\chaves\client_secret.json, com o meu e-mail como usuário de teste.

Depois rode o "auth" de cada canal. Eu faço o login na janela que abrir.
Confira que _base\chaves\ está ignorada: git check-ignore -v _base\chaves\youtube.txt

PASSO 8. Teste de sanidade (LEIA-ME seção 8)
- Rode os testes do LEIA-ME.
- Faça um corte de teste curto, de um vídeo público meu ou de um criador que permite cortes. Ele fica salvo e NÃO é postado.
- Confira 1 quadro do corte comigo.

PASSO 9. Piloto automático (só com o meu ok)
- Mostre os modelos em _base\tarefas-agendadas\, já preenchidos com os meus dados.
- Sugira os horários.
- Crie as tarefas agendadas SÓ depois que eu aprovar o texto de cada uma.
- Deixe o canal documentário em "Modo: COM APROVAÇÃO".

PASSO 10. Fechamento
- Faça um resumo do que foi instalado e do que ficou pendente para mim.
- Liste os próximos 3 passos.
- Lembre que:
  - o token do Google em modo de teste vence em ~7 dias;
  - posso pedir "renove o token" quando a rotina avisar.

=====
