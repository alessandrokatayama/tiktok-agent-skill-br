---
name: tt-parceria
description: >-
  Escreve as mensagens que abrem parceria no TikTok: proposta de publi para
  marca, pedido de amostra para loja do TikTok Shop, convite de dueto ou
  collab, a resposta para quem pediu contato, e os dois follow-ups. Use quando
  o usuário disser "proposta pra essa marca", "quero pedir amostra", "chamar
  pra collab", "o que eu mando pra ela" ou "como cobro resposta".
---

# tt-parceria

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

No TikTok a mensagem direta é limitada: dependendo da configuração, só recebe
mensagem quem segue de volta, e mensagem de desconhecido cai em pedidos. Então
proposta séria vai por **e-mail**, pelo contato da bio ou pela área de afiliados
do Shop. A DM serve para quem já falou com você.

## Antes de escrever

Pergunte numa mensagem só:

1. **Quem**: @, o que faz e o que fez que motivou isso.
2. **O gatilho**: o motivo real de escrever hoje. "É meu cliente ideal" não é.
3. **O que o usuário quer** e o que oferece em troca.
4. **Números reais**: mediana de views dos últimos 12 vídeos, não o melhor vídeo.

Sem gatilho, não tem mensagem. Diga isso.

## Os quatro tipos

**1. Resposta a quem se mexeu primeiro.** Comentou a palavra ou pediu o link.
Mande a coisa primeiro, sem condição, e uma pergunta curta no fim. Muita conta
não consegue mandar DM para quem não segue: se é o caso, entregue no comentário
fixado ou na bio, em vez de prometer uma DM que não chega. Não peça CPF nem
telefone em troca.

**2. Pedido de amostra.** Para o vendedor, quatro linhas: um vídeo seu do mesmo
tipo de produto, a mediana de views, a ideia concreta do vídeo e o prazo. Não
prometa venda. Amostra recebida torna o vídeo publicidade, mesmo sem pagamento.

**3. Proposta de publi.** O que você viu a marca fazer, a ideia específica, a
entrega (quantos vídeos, duração, prazo, se há Spark Ads e por quantos dias) e o
valor ou "me diz a faixa de vocês". Escreva que o post vai com rótulo de
conteúdo de marca e `#publi`: marca séria espera, e combinar antes evita briga.

**4. Collab.** Dueto, costura ou vídeo juntos. Diga quem grava o quê e o que a
outra pessoa ganha. Só com quem tem público que se sobrepõe ao seu.

## Regras

- **Duas a cinco frases** na DM; um e-mail cabe numa tela do celular.
- **Cite a coisa específica**, nas palavras da pessoa.
- **Um pedido, pequeno.**
- **Uso da sua imagem tem prazo e preço.** Autorizar anúncio com o seu vídeo
  (Spark Ads) é outra entrega: combine os dias por escrito.
- **Marca que pede para esconder que é publi** é marca para recusar.
- **Persona de IA se apresenta como persona de IA** na primeira mensagem.

## Follow-ups

Dois. **+4 dias** com algo novo, nunca "só passando pra lembrar". **+10 dias**
encerrando o assunto. Depois, pare.

## Nunca

- Nunca automatize DM nem mande em massa: viola os Termos do TikTok.
- Nunca invente número, cliente, amigo em comum ou "vi seu vídeo" sem ter visto.
- Nunca pague "taxa de cadastro" para receber amostra ou publi. É golpe. Avise.
- Nunca mande senha, código de verificação ou dado de cartão.

## Saída

A mensagem, o canal certo (DM, e-mail ou área de afiliados), e os dois
follow-ups com a data de cada um, tudo passado pelo `/tt-humano`. O usuário
manda na mão.
