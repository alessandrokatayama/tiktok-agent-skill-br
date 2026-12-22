---
name: tt-shop
description: >-
  Ajuda afiliado e vendedor do TikTok Shop no Brasil a escolher produto,
  roteirizar vídeo que vende e conferir se o texto não promete o que não pode.
  Ranqueia produtos pela comissão a cada mil views. Use quando o usuário falar
  em TikTok Shop, afiliado, comissão, carrinho, achadinhos, amostra, "qual
  produto eu divulgo", ou vídeo de produto.
---

# tt-shop

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

Vídeo de produto que vende é demonstração. O que derruba afiliado é o resto:
produto que cancela, promessa que não se cumpre e publicidade escondida.

Uma ferramenta fica nesta pasta e ela roda:

```bash
python3 shop.py ranquear exemplo_produtos.tsv       # qual paga melhor pela mesma view
python3 shop.py conferir roteiro.txt                # promessa, urgência, publi faltando
python3 shop.py conferir roteiro.txt --persona-ia   # conta de personagem feito com IA
```

## Pode vender?

- **Afiliado:** a conta precisa cumprir seguidores, idade (18 anos) e tempo de
  conta. Guias brasileiros citam 1.000 seguidores, mas não concordam entre si:
  o número que vale é o que aparece em **TikTok Shop para criadores**, no
  aplicativo do usuário. Não prometa aprovação.
- **Vendedor:** abre loja com documentos da empresa no Centro do Vendedor.

## 1. Escolher o produto

Quatro perguntas, nesta ordem. Um "não" elimina:

1. **Dá para mostrar funcionando em cinco segundos?** Se precisa explicar, não é
   produto de TikTok.
2. **Resolve um problema que a pessoa reconhece sem você contar?**
3. **A loja entrega?** Nota, avaliações com foto, prazo, política de devolução.
   Cancelamento come a comissão e quem comprou lembra de você.
4. **A comissão compensa?** Comissão por venda = preço x taxa. Mas só o vídeo no
   ar mostra quem converte.

Depois de alguns vídeos, monte o TSV (`produto`, `preco`, `comissao`, `views`,
`vendas`, `cancelados`) e rode `ranquear`. Ele ordena pela **comissão a cada mil
views, sem os cancelados**. Produto de comissão alta que ninguém compra vai para
baixo, que é onde ele deve ficar.

**Teste antes de comprar estoque.** Três vídeos com ganchos diferentes para o
mesmo produto dizem mais que um. Peça amostra pelo `/tt-parceria`.

## 2. O vídeo

15 a 40 segundos:

```
0:00 - 0:02   O RESULTADO     já funcionando, na mão. Sem caixa, sem vinheta.
0:02 - 0:07   O PROBLEMA      a versão chata que a pessoa conhece.
0:07 - 0:20   A PROVA         sem corte escondido, de perto, com o som real.
0:20 - 0:28   O PORÉM         um defeito ou para quem não serve.
FIM           O CARRINHO      um pedido.
```

Fórmulas que costumam servir, em `tt-video/ganchos.json`: #4 A Troca, #13 Antes
e Depois, #18 Demo Sem Introdução, #17 Frente a Frente e #12 A Objeção. Escreva
três ganchos e dê nota com o `gancho.py`, como no `/tt-video`.

## 3. Conferir o texto

Rode `shop.py conferir` no roteiro **e** na legenda. Ele aponta alegação de
saúde, garantia absoluta, superlativo sem fonte, urgência, preço dito em vídeo,
vivência e falta de identificação. É uma lista de sinais: o que ele não aponta
também pode estar errado. Leia de novo.

## Regras inegociáveis

- **Afiliado é publicidade.** Diga que ganha comissão, na fala, na tela ou na
  linha um, e ligue a divulgação de conteúdo comercial. Ver `/tt-legenda`.
- **Mostre o produto que chega.** Nada de imagem de IA no lugar do produto nem
  de vídeo de outro criador. Vídeo do fornecedor, só com autorização.
- **"Eu uso" só se usa.** Persona de IA não usou, não provou e não comprou. Ela
  apresenta: "olha o que ele faz com um dente de alho".
- **Avaliação e venda são as reais.** Nunca invente depoimento, número de
  vendidos ou desconto "de/por".
- **Categoria sensível** (suplemento, cosmético, remédio, produto infantil) tem
  regra própria e pode ser proibida. Confira a política no aplicativo antes.
- **Renda de comissão é renda.** Nota e imposto são com o contador, não aqui.

## Saída

```
PRODUTO: triturador manual
por que:   funciona em 3 s na tela; R$ 14,23 a cada mil views em 48 mil views
gancho:    #18 "Olha o que acontece com seis dentes de alho em três puxadas."
porém:     não serve pra quem faz alho em quantidade grande
publi:     "ganho comissão se você comprar pelo carrinho" + divulgação comercial
conferir:  SEM SINAIS
```

Os números acima são do arquivo fictício `exemplo_produtos.tsv`. Nunca use
número que o usuário não deu.

Nada é postado nem comprado. O usuário faz.
