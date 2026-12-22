---
name: tt-anuncios
description: >-
  Lê o relatório exportado do TikTok Ads Manager e mostra o que cada campanha
  custou e entregou: CPM, CPC, custo por resultado e ROAS. Também gera
  rascunho de Spark Ads ou de campanha pausada, sem publicar nada. Use quando
  o usuário falar em anúncio, tráfego pago, impulsionar, Promover, Spark Ads,
  "quanto custou" ou colar números de campanha.
---

# tt-anuncios

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

Anúncio bom não é o que gasta mais: é o que entrega o resultado mais barato.
Esta skill lê os números que você já tem, calcula e ranqueia. Ela não cria
campanha e não mexe em nada.

## Lendo o relatório

No TikTok Ads Manager, exporte a tabela de campanhas em CSV e rode:

```bash
python3 anuncios.py campanhas.csv
python3 anuncios.py exemplo_campanhas.tsv --json
```

Reconhece colunas em português ou inglês: campanha, custo, impressões, alcance,
cliques, conversões ou resultados, custo por conversão (CPA) e receita. Só
campanha e custo são obrigatórias. A linha "Total" do fim é ignorada. Se o
arquivo veio em .xlsx, salve como CSV antes. O `exemplo_campanhas.tsv` é
fictício.

Nunca invente dado de campanha. Sem export, peça o export.

## As métricas

- **CPM**: custo por mil impressões. **CPC**: custo por clique.
- **Custo por resultado**: é o ranque, menor primeiro. Sem resultado, vai para o
  fim.
- **ROAS**: receita dividida por gasto, só com receita no arquivo. Compare com a
  sua margem: ROAS 2 com margem de 30% é prejuízo.

Compare campanhas do mesmo objetivo. Custo por visualização não se compara com
custo por venda.

## Antes de pôr dinheiro

1. **Impulsione o que já funcionou sozinho.** Vídeo com múltiplo de 2x ou mais no
   `/tt-auditoria` é candidato. Anúncio não salva gancho ruim, só paga para mais
   gente pular.
2. **Prefira Spark Ads.** É o anúncio feito com um post de verdade: curtidas,
   comentários e seguidores ficam no post. Vídeo de outro criador precisa do
   código de autorização que **ele** gera, com prazo.
3. **"Promover" no aplicativo** é simples e tem menos controle. Serve para
   testar com pouco.
4. **Teste três ganchos, não três públicos.** O criativo decide primeiro.
5. **Confira o áudio.** Anúncio só pode usar música liberada para uso comercial.
6. **Olhe estoque, página e WhatsApp** antes de pagar para mandar gente.

## Rascunho

```bash
python3 anuncios.py propor-impulsionar --post "https://www.tiktok.com/@conta/video/123" --verba 100
python3 anuncios.py propor-campanha --campanha "Lançamento" --objetivo vendas --verba-total 500
```

Sai só um JSON com o status `rascunho — NÃO publicado, NÃO ativado`. Quem cria e
ativa é o usuário, no TikTok Ads Manager. O TikTok tem verba mínima, que muda;
confira na tela.

## Saída

O ranking, depois três linhas suas: o que pausar, o que manter e o próximo teste,
cada uma com o número que sustenta. Diga também quando o volume é pequeno demais
para concluir. Detalhes em `docs/anuncios.md`.
