---
name: tt-legenda
description: >-
  Escreve e revisa a legenda de um vídeo ou foto do TikTok em português do
  Brasil: o que aparece antes do "mais", os termos de busca, até cinco
  hashtags, um pedido só e a identificação de publicidade. Use quando o
  usuário pedir legenda, hashtags, SEO do TikTok, "o que eu escrevo embaixo
  desse vídeo", ou colar uma legenda para revisar.
---

# tt-legenda

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

Uma ferramenta fica nesta pasta e ela roda:

```bash
python3 legenda.py legenda.txt
python3 legenda.py legenda.txt --busca "air fryer pequena,receita rápida"
```

Ela mostra a legenda como ela aparece por cima do vídeo: o começo numa caixa, o
resto atrás do toque. O corte padrão de 90 caracteres é estimativa conservadora,
não número oficial; muda com o aparelho, e dá para trocar com `--corte`.

## A função da legenda no TikTok

O vídeo já fisgou, ou não fisgou. A legenda não é um segundo gancho. Ela tem
três trabalhos:

1. **Dizer do que é o vídeo com as palavras que as pessoas buscam.** Muita gente
   usa o TikTok como buscador, e o texto da legenda, o texto de tela e a fala
   ajudam a plataforma a entender o assunto.
2. **Dar o contexto que não coube no vídeo.**
3. **Fazer um pedido.**

No modo foto a legenda pesa mais, porque a pessoa fica mais tempo parada. Lá a
linha um pode ser gancho.

## O formato

```
Linha 1     o assunto, com o termo de busca principal, numa frase normal.
            Se é publi, a identificação vem aqui.
Corpo       de zero a três frases curtas. Vídeo não precisa de textão.
O pedido    um. Comentar, salvar, seguir ou ir ao carrinho. Um.
Hashtags    até cinco, no fim, ou nenhuma.
```

O teto do aplicativo é de 4.000 caracteres, mas ferramentas de agendamento
aceitam 2.200 em vídeo. O revisor avisa quando passa disso. Quase nada precisa
de mais de 300.

## Hashtags

O TikTok passou a limitar a **cinco por post** em agosto de 2025. Use de duas a
cinco, específicas, como etiqueta de assunto: `#marmitafit`, `#mei`,
`#organizacaodecozinha`. `#fyp`, `#foryou`, `#viral`, `#parati` e
`#tiktokbrasil` não descrevem nada; o revisor aponta.

Acento importa: `#promoção` e `#promocao` podem ser etiquetas diferentes. Abra
as duas na busca e use a que o público usa.

## Termos de busca

Peça ao usuário dois ou três termos. Se ele não souber, mande digitar o assunto
na busca do TikTok e copiar as sugestões que aparecem: é o jeito como as pessoas
escrevem, de graça. O termo principal vai em três lugares: na fala dos primeiros
segundos, no texto de tela e na linha um da legenda.

## Publicidade

É publicidade se o vídeo é pago, se o produto veio de graça ou se há **comissão
de afiliado, inclusive o carrinho do TikTok Shop**. Então:

- **Ligue a divulgação de conteúdo comercial** antes de postar. "Sua marca"
  quando é o próprio negócio (o vídeo ganha o rótulo de conteúdo promocional);
  "Conteúdo de marca" quando é de terceiro (rótulo de parceria paga). O TikTok
  exige isso e diz que o rótulo não reduz a distribuição. Depois de publicado,
  não dá para trocar: é apagar e postar de novo.
- **Diga também em palavras**, na primeira linha: `#publi`, "publicidade" ou
  "link de afiliado". O guia do CONAR pede identificação visível sem precisar
  abrir o texto, e afiliado conta.

O revisor dá ERRO quando a identificação só aparece depois do corte. Não decida
pelo usuário se é publi: pergunte.

## Conteúdo feito com IA

O TikTok exige rótulo em conteúdo gerado por IA com imagem, áudio ou vídeo
realista. Se o vídeo usa cena, voz ou pessoa gerada, lembre o usuário de ligar
"Conteúdo gerado por IA" nas opções do post. Na dúvida, ligue. É proibido, mesmo
com rótulo, usar a imagem de menor de idade ou de pessoa comum sem autorização.

## Regras

- **Link na legenda não é clicável.** Vai para a bio, para o carrinho do TikTok
  Shop ou para o comentário fixado, como texto.
- **Um pedido.** O `legenda.py` conta.
- **Palavra-chave de comentário** é uma palavra, sem espaço, sem emoji e sem
  acento, e também falada no vídeo.
- **Sorteio de empresa** precisa de autorização prévia do Ministério da Fazenda.
  Avise antes de escrever.
- **"Fonte: site.com.br" não é link**, é citação, e o revisor não reclama.

## O ciclo

1. Pergunte: é publi, recebido ou afiliado? Tem IA realista?
2. Escreva a partir dos termos de busca.
3. Passe pelo `/tt-humano`.
4. Rode o `legenda.py` com `--busca`. Corrija todo ERRO e decida cada ATENÇÃO
   em voz alta.
5. Entregue o bloco pronto para copiar e o recibo:

```
LEGENDA PRONTA
visível:    84 de 90 caracteres antes do corte
publi:      sim, "#publi" na linha 1 + divulgação comercial (Conteúdo de marca)
IA:         não
pedido:     um, carrinho do TikTok Shop
hashtags:   3
busca:      "triturador de alho" na linha 1
revisor:    PRONTA
```

Nada é postado. O usuário cola.
