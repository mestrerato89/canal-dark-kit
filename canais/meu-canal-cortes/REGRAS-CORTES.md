# Regras do canal de cortes

Cortes curtos de lives e vídeos de terceiros, postados no YouTube Shorts e no TikTok. Comece com **1 conta no YouTube e 1 no TikTok**. Não crie contas em massa.

## O que é um corte
- Um trecho **curto**, de 7 a 45 s, tirado de uma live ou VOD.
- Leva **gancho na tela**, **legenda palavra por palavra** e uma frase sua.
- Nunca publique a live inteira nem blocos longos.
- **Dê crédito sempre**, na descrição ou na legenda: "Corte de <criador>".
- O link do momento fica registrado em `cortes/fontes.csv`.
- Nunca esconda, corte nem borre a marca do criador.

## O que a automação NÃO faz
1. Não republica lives ou VODs inteiros, nem trechos longos.
2. Não tira o crédito nem tenta enganar o Content ID. Nada de acelerar, espelhar ou mudar o tom do áudio para escapar da detecção.
3. Não corta quem proíbe cortes. A proibição pode estar no painel do canal, nas regras do criador ou num pedido por mensagem.
4. Não posta vazamento, pirataria nem promessa de "jogue antes do lançamento".
5. Não cria contas nem posta em várias contas.

## Porta automática antes de postar (`ferramentas/checar.py`)
Se a checagem falhar, o corte **não é postado**. O motivo é registrado e você é avisado. A checagem confere:
- duração entre 7 e 45 s (o formato DINÂMICO aceita 45 a 65 s, 1 por dia), 1080x1920 e áudio presente;
- crédito na legenda e `fontes.csv` preenchido com canal, link com horário, data e tipo de permissão;
- criador fora de `bloqueados.txt`;
- ausência de palavras proibidas ("vazamento", "baixar de graça", "play early");
- gancho nos primeiros 2 s e legenda legível.

## Quando alguém pedir remoção
1. Tire o vídeo do ar **no mesmo dia**.
2. Anote em `takedowns.md` quem pediu, quando e qual vídeo.
3. Ponha o criador em `bloqueados.txt`.

Strike de direitos autorais conta: 3 strikes apagam o canal.

## Riscos que você aceita
- Reclamação de direitos (Content ID) ou strike pode acontecer mesmo com crédito.
- Cortes puros costumam **não entrar** no YPP do YouTube nem no programa de criadores do TikTok, porque esses programas exigem conteúdo original.
- O dinheiro tende a vir de três fontes: campanhas pagas por mil views, vídeos originais do canal e, mais tarde, os programas das plataformas.

## Prefira (menos risco, mesma velocidade)
- Criadores com política de cortes pública.
- Campanhas de clipes, como Whop/Clip.
- Clipes feitos pelo próprio criador.

## Links
**Escolha a sua regra e anote aqui.** Este projeto usa: nenhum link em título, descrição ou legenda, só "Corte de <criador>" e hashtags. Link na bio só quando a plataforma liberar.
