---
name: tt-fotos
description: >-
  Monta post de fotos do TikTok (modo foto, o carrossel de arrastar): a capa
  que ganha o arraste, o texto de cada imagem e os arquivos em 1080x1920. Use
  quando o usuário pedir carrossel para TikTok, post de fotos, slides, lista
  em imagens, passo a passo em fotos, ou quiser transformar um texto em
  sequência de imagens.
---

# tt-fotos

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

O modo foto divide o Para Você com os vídeos: a pessoa arrasta, ou as imagens
passam sozinhas, com música por cima. Premia lista, passo a passo e comparação.

## Quando usar em vez de vídeo

Use fotos quando a ideia tem **sequência e merece print**: receita, checklist,
antes e depois, cinco opções lado a lado. Use vídeo quando tem movimento, rosto
ou um resultado acontecendo. Afirmação sozinha é vídeo: passe para o `/tt-video`.

## Estrutura

6 a 10 imagens. O limite do TikTok é 35, e 35 é um álbum que ninguém termina.

```
1         CAPA      o gancho em 6 palavras ou menos, mais uma linha de promessa.
2         O QUE     por que importa, numa frase.
          ESTÁ EM
          JOGO
3 a N     UMA IDEIA POR IMAGEM. Título de 3 a 7 palavras, até 25 palavras embaixo.
N+1       RESUMO    tudo numa lista. É a imagem do print.
ÚLTIMA    PEDIDO    um só.
```

## Regras

- **Texto dentro da área segura.** Em 1080x1920, texto essencial entre
  y=240 e y=1260, com 120 pixels livres de cada lado, e deixe livres os 180 pixels da
  direita na metade de baixo, onde ficam os botões. A legenda cobre o rodapé.
- **Vertical ocupa a tela.** Arte 4:5 do Instagram aparece com faixa em cima e
  embaixo. Refaça em 9:16 em vez de reaproveitar.
- **Ninguém lê no tempo automático.** Se a imagem passa sozinha, 25 palavras já
  é o teto. Menos é melhor.
- **Escolha o áudio.** Post de fotos sem som parece erro. Conta comercial usa a
  biblioteca comercial; ver `/tt-video`.
- **Numere** (3/8) e ponha o @ em toda imagem: print viaja sem você.
- **Foto e vídeo não se misturam** no mesmo post.
- **Foto de produto é a do produto real.** Imagem de IA realista precisa do
  rótulo de IA e não pode mostrar o produto diferente do que chega.
- **Publi e afiliado** se identificam igual. Ver `/tt-legenda`.

## Gerando os arquivos

Escreva o texto num JSON (o modelo está em `exemplo_fotos.json`) e rode:

```bash
python3 render.py exemplo_fotos.json --saida fotos.html
```

O `render.py` confere as regras e avisa quando uma estoura. O `template.html` já
vem em 1080x1920 com a área segura no espaçamento; troque `--destaque` pela cor
da conta. Depois exporte cada slide como JPG com o conversor que você já usa. Se
a conta tem skill de marca ou design system, siga o dela.

## Saída

Primeiro o texto imagem por imagem, para o usuário editar. Só gere os arquivos
depois do sim. Passe tudo pelo `/tt-humano`.

```
FOTOS  ·  8 imagens

1  CAPA      5 POTES QUE NÃO VAZAM
             Testados de cabeça pra baixo, com água.
2  EM JOGO   Mochila molhada custa mais que o pote.
...
7  RESUMO    Os cinco, em ordem de preço.
8  PEDIDO    Salva pra quando for comprar.

Áudio: instrumental calmo, da biblioteca comercial.
```

O exemplo mostra formato. Teste, preço e resultado só entram se forem do usuário.

## Acessibilidade

Número, preço e data precisam estar no texto da legenda também, não só na
imagem. Contraste alto e fonte grande.

Nada é postado. O usuário posta.
