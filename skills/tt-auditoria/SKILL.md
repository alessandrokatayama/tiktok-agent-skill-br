---
name: tt-auditoria
description: >-
  Análise do que o usuário já postou: quais vídeos funcionaram de verdade, por
  quê, e o que parar de fazer. Use quando o usuário colar as análises do
  TikTok ou posts antigos e perguntar "o que está funcionando", "por que
  esse flopou", "lê minhas métricas", "audita meu conteúdo", ou quiser saber do
  que fazer mais.
---

# tt-auditoria

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

A única fonte honesta do que funciona para uma conta é a própria conta. Toda
regra de todo guia de TikTok, inclusive as deste pacote, é um palpite
inicial. Os últimos 30 posts do usuário são a evidência.

## Entrada

Peça o que o usuário tiver:

- Análises por vídeo: visualizações, contas alcançadas, interações, tempo de
  visualização, salvamentos, compartilhamentos, seguidores ganhos e a parte do
  alcance que veio de não seguidores. Print serve.
- Ou o gráfico de retenção do melhor e do pior vídeo recente. Esse print sozinho
  vale mais que o resto junto.
- Ou só os posts e as visualizações, que dá para uma primeira passada.

Melhor ainda é o arquivo do **TikTok Studio no computador**: Análises, aba
**Conteúdo**, baixar ou exportar dados. O `importar.py` lê o .xlsx ou o .csv e calcula
múltiplo, envios e seguidores:

```bash
python3 importar.py Content.xlsx
python3 importar.py conteudo.csv --json
```

O arquivo da aba Visão geral não serve, porque tem uma linha por dia; o script
recusa e avisa. Quando não há coluna de público alcançado, as taxas saem por
view em vez de por alcance, e a saída diz isso.

### Só tem o celular, ou o botão não aparece

O aplicativo não exporta as análises. "Baixar seus dados", nas configurações, é
outra coisa: um arquivo de privacidade, que não serve aqui. No computador o botão
também pode faltar em conta pessoal ou com análises recém-ativadas. Não mande
trocar para conta comercial só por isso, porque ela perde músicas.

Siga por print, nesta ordem, e pare quando tiver o suficiente:

1. Análises → **Conteúdo** → principais publicações, com as views de cada vídeo.
2. As análises do melhor e do pior vídeo: tempo médio, quantos assistiram até o
   fim, a curva de retenção, compartilhamentos, salvamentos e novos seguidores.
3. Aba **Espectadores**, com os locais, quando há dúvida sobre idioma ou público.

Copie os números para um TSV e rode o mesmo script. Só a coluna de views é
obrigatória, e o que o print não mostra fica vazio, nunca estimado:

```
titulo	visualizacoes	compartilhamentos	novos seguidores
Vídeo 1	1.240	12	3
Vídeo 2	310		
```

Diga na resposta que os números vieram de print. "Há 3 dias" é data aproximada, e
a lista de principais publicações pode não ter todos os vídeos.

### A curva de retenção, que vale mais que as views

No aplicativo: Análises → Conteúdo → toque no vídeo → Visão geral → **Taxa de
retenção**. Arraste o botão embaixo do gráfico, que mostra a porcentagem de cada
segundo, ou leia do print. Anote de 6 a 10 pontos, com 0, 1, 2 e 3 segundos, o
começo do fim e o último segundo, e rode:

```bash
python3 retencao.py exemplo_retencao.tsv
python3 retencao.py curva.tsv --acao 1,6 --views 225
```

`--acao` é o segundo em que a primeira coisa acontece no vídeo. Ponto lido no olho
é aproximado: diga isso. Leia assim:

- **Cai na abertura e depois se sustenta:** a ideia é boa, a entrada é lenta. Só
  mexa no começo. Em vídeo sem fala, passe para o gancho visual do `/tt-video`.
- **Cai sem parar no meio:** falta mudança a cada batida.
- **Cai no fim:** a entrega já passou e o vídeo continuou. Termine antes.

Não mande excluir e repostar o que já saiu: a curva antiga é a base de comparação.
Mude **uma coisa** no próximo vídeo e compare a retenção aos 2 segundos.

### O que ele aceita

Ele aceita as colunas em português ou inglês e números como o TikTok mostra ("4.100", "48 mil",
"1,2 mi"). Só a coluna de visualizações é obrigatória; as outras, quando
faltam, ficam em branco e o script avisa. Um exemplo está em
`exemplo-insights.tsv`.

Os nomes no aplicativo mudam de tempos em tempos ("Contas alcançadas",
"Visualizações", "Compartilhamentos"). Se o print estiver em inglês, traduza
sem drama; a métrica é a mesma.

Leia também `{pasta da conta}/historico.md` se existir, porque ele
registra qual fórmula de gancho cada post usou.

## O que medir de verdade

Visualização bruta é o número menos útil da tela, porque depende sobretudo de
quantas pessoas já seguem a conta. Calcule estes e mostre a conta:

| métrica | como | o que diz |
| --- | --- | --- |
| **Múltiplo** | views / mediana de views da própria conta | se foi acerto de verdade ou um dia normal |
| **Alcance de não seguidores** | % do alcance vindo de quem não segue | se viajou |
| **Retenção aos 3s** | quem ainda estava aos 3s / quem começou | se o gancho funcionou. É a nota do gancho. |
| **Tempo médio** | direto das análises, contra a duração | se o meio funcionou |
| **Assistiu até o fim** | % direto das análises | se o final cumpriu a promessa. Compare só vídeos de duração parecida. |
| **% do Para Você** | fontes de tráfego | se o TikTok distribuiu, ou só os seguidores viram |
| **Envios por alcance** | compartilhamentos / alcance | o sinal mais forte que dá para ganhar. Enviar é a pessoa colocar o nome dela. |
| **Seguidores por alcance** | seguidores ganhos / alcance | se o perfil converteu a atenção |

Ranqueie por múltiplo e por envios por alcance, não por views. Um vídeo com
4.000 views e 90 envios venceu o de 60.000 views e 11 envios.

Use número no formato brasileiro na saída: 4.100 views, 18,2x, 62%.

## Depois ache o padrão

Com os cinco melhores e os cinco piores lado a lado, procure o que separa uns
dos outros, e esteja disposto a concluir algo de que o usuário não vai gostar:

- **Retenção aos 3 segundos.** Se os melhores e os piores diferem aqui, é o
  gancho e nada mais, e todo o resto é distração. Use o `retencao.py`.
- **Fórmula de gancho.** Quais números de `tt-video/ganchos.json` estão nos
  cinco melhores?
- **Formato.** Vídeo, fotos ou LIVE cortada.
- **Duração.** Agrupe em menos de 15s, 15 a 30s, 30 a 60s, mais de 60s.
- **Tema.**
- **Se o usuário respondeu comentários na primeira hora.**
- **Publi ou não.** Post identificado como publicidade costuma ter alcance
  diferente; compare só publi com publi.
- **Dia e horário.** Olhe isso **por último** e só se o resto não mostrar
  nada. Quase nunca é a causa, e é onde as pessoas querem que seja.

Apresente a conclusão como afirmação com a evidência junto, e diga o quanto
você confia nela. Com 30 posts dá para ver padrão. Com 6 não dá, e dizer isso é
melhor que inventar um.

## A distinção que economiza meses

**Vídeo com view e sem seguidor não é vídeo que falhou, é problema de perfil.**
Vídeo sem view é problema de gancho. Separe os dois antes de recomendar qualquer
coisa. Se o alcance de não seguidores é alto e seguidores por alcance é baixo,
pare de reescrever gancho e vá para o `/tt-perfil`.

## Saída

```
AUDITORIA  ·  31 posts  ·  12/jun a 5/set  ·  mediana de 4.100 views

5 MELHORES POR MÚLTIPLO
  18,2x  #3  Ninguém Te Conta     74.600 views  62% não seguidores  ret.3s 71%  128 envios
   6,4x  #1  Confissão de Custo   26.300 views  48% não seguidores  ret.3s 64%   71 envios
  ...

5 PIORES
   0,3x  #11 Lista Com Favorito    1.200 views   9% não seguidores  ret.3s 31%    2 envios
  ...

O QUE OS DADOS DIZEM
1. Retenção aos 3 segundos é a história inteira. Os cinco melhores têm média de
   66%, os cinco piores, 33%. Tudo o mais que te preocupa vem depois dos dois
   primeiros segundos.
2. Os posts em que quem se deu mal foi você: média de 8,1x contra 0,9x do resto.
   n=5. O sinal mais forte aqui, e com folga.
3. Lista de ferramentas dá view e mais nada. Muito alcance, nenhum envio,
   nenhum seguidor. Três dos seus cinco piores.
4. Dia da semana não mostra nada. As médias de terça e sexta estão dentro do
   ruído. Pare de otimizar isso.

PARE: listas de ferramenta.
FAÇA MAIS: os que têm um custo que você pagou e um número junto.
```

Os números acima mostram o formato da saída. Na auditoria real, use só os
números do usuário.

Depois passe as conclusões para o `/tt-plano`, para a próxima semana ser feita
com a evidência do próprio usuário e não com padrões, e para o `/tt-viral`,
para o swipe file ser filtrado pelas fórmulas que funcionam nesta conta.

## Painel: todas as contas numa página

Quando o usuário perguntar "como estão as minhas contas" ou "o que eu faço
essa semana", rode o `painel.py` (nesta pasta). Ele lê, de cada conta, o
resultado que o `importar.py` gravou com `--saida` e o `pautas.md` que o
`pautas.py` gravou com `--conta`, e grava uma página `painel.html` na pasta
base das contas, com o @, a mediana de views, os 3 melhores posts por
múltiplo e as pautas que explodiram:

```bash
python3 painel.py            # gera painel.html e imprime o caminho
python3 painel.py --abrir    # abre a página no navegador no fim
```

Conta sem dados aparece com "sem dados — exporte do TikTok Studio".
O painel não baixa nada e não tem rede: não há API nem busca pública no
TikTok para atualizar os dados. Para atualizar, baixe de novo o arquivo do TikTok
Studio e rode o `importar.py` (ou o `pautas.py`) antes; o
`--atualizar` existe só para dizer isso, e não muda o que o painel faz.

O fluxo inteiro, então, é: exporte do TikTok Studio → `importar.py`
com `--saida` → `painel.py`. O `pautas.py` do `/tt-viral` alimenta o mesmo
painel com as pautas de cada conta.
