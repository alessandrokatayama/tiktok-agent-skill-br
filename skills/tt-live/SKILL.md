---
name: tt-live
description: >-
  Planeja uma LIVE do TikTok do começo ao fim: tema, roteiro em blocos que se
  repetem, falas para quem acabou de entrar, oferta de produtos, moderação e o
  que vira vídeo depois. Use quando o usuário disser "vou fazer uma live",
  "roteiro de live", "live shopping", "o que eu falo na live", ou "ninguém
  fica na minha live".
---

# tt-live

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

Numa LIVE as pessoas entram e saem o tempo todo. Quase ninguém vê do começo. Por
isso o roteiro não é uma linha, é um **ciclo que se repete**, e quem entra em
qualquer minuto precisa entender em dez segundos o que está acontecendo.

## Antes: dá para abrir?

- **Seguidores:** o mínimo costuma ser 1.000, e o TikTok muda isso por conta e
  região. Se o botão LIVE não aparece, a conta ainda não tem o recurso.
- **Idade:** só maior de 18 anos recebe presentes. As fontes divergem sobre a
  idade mínima para abrir; confira no aplicativo e não oriente menor a abrir.
- **Não existe atalho.** Comprar seguidor ou usar "truque para liberar" viola as
  regras e pode custar a conta.

## O ciclo de 10 a 15 minutos

```
0:00   QUEM CHEGOU   "Se você entrou agora: estou montando cinco marmitas com R$ 40."
0:30   A COISA       o que se faz ao vivo. A mão se mexe, algo acontece.
6:00   PERGUNTAS     três comentários lidos em voz alta, com o nome da pessoa.
9:00   O PEDIDO      um: seguir, tocar no carrinho ou mandar pergunta.
10:00  O GANCHO      o que vem no próximo bloco. "Daqui a pouco eu abro a de ontem."
       volta ao começo
```

Repita a frase de quem chegou a cada 3 a 5 minutos. Para você é repetição; para
quem entrou é a primeira vez.

## Regras

- **Tenha uma coisa para fazer com as mãos.** Live de só conversar depende de
  público que já existe.
- **Título que diz o que acontece**, não "bate-papo". "Consertando a planilha de
  vocês ao vivo".
- **Poste um vídeo antes, no mesmo dia,** sobre o tema. Quem vê pode cair na
  LIVE enquanto ela está aberta.
- **Leia o comentário antes de responder.** Quem entrou não viu a pergunta.
- **Um moderador** a partir de algumas dezenas de pessoas, e lista de palavras
  bloqueadas pronta.
- **Nunca peça presente em troca de promessa**, nem faça disputa que envolva
  humilhação ou risco.
- **Nada de gravação passando por ao vivo.** Se é apresentador de IA, diga na
  tela o tempo todo e ligue o rótulo.
- **Não resolva crise ao vivo.** Ver `/tt-crise`.

## LIVE com produto

De três a cinco produtos, não vinte. Para cada um:

1. O problema, em uma frase.
2. O produto na mão, funcionando, de perto.
3. Para quem **não** serve. É a frase que mais vende, porque ninguém diz.
4. Preço e condição lidos do carrinho naquela hora.
5. Pedido, e volta para a pergunta de alguém.

Diga no começo de cada ciclo que é publicidade ou que você ganha comissão, e
ligue a divulgação de conteúdo comercial da LIVE. "Últimas unidades" só se
forem. Antes de abrir, passe o roteiro de venda pelo `shop.py conferir` do
`/tt-shop`.

## Depois

Baixe a gravação e passe para o `/tt-reaproveitar`: a pergunta que mais
apareceu é o primeiro vídeo. Anote em `{pasta da conta}/historico.md` a duração,
o pico de pessoas, os seguidores ganhos e o que se vendeu.

## Saída

```
LIVE  ·  quinta, 20h (Brasília)  ·  60 min, 4 ciclos de 15

título       Cinco marmitas com R$ 40, ao vivo
quem chegou  "Entrou agora? Já foram duas marmitas, faltam três e R$ 22."
ciclo 1      arroz de forno       produto: pote de vidro
...
vídeo antes  17h, a compra no mercado
checar       bateria, luz, som, moderador, estoque e preço no carrinho
```

Esta skill não abre a LIVE. O usuário abre.
