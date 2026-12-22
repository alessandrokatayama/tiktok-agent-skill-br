# Anúncios no TikTok: Spark Ads, Promover e o relatório

A `/tt-anuncios` só lê arquivo. Não há token, API nem acesso à sua conta.

## Baixar o relatório

1. Abra o TikTok Ads Manager no computador.
2. Na aba de campanhas, escolha o período e as colunas: custo, impressões,
   alcance, cliques (destino), conversões, custo por conversão e, se houver, o
   valor das compras.
3. Exporte em CSV e rode `tt anuncios campanhas.csv`.

## Spark Ads

É o anúncio feito com um post que já existe, da sua conta ou de um criador que
autorizou.

- **Post seu:** vincule a conta do TikTok ao Ads Manager.
- **Post de outro criador:** ele abre o vídeo, liga a autorização de anúncio,
  escolhe os dias e manda o código. Sem o código, não rode.
- **Combine antes, por escrito:** quantos dias, quanto custa e o que acontece no
  fim. Autorizar anúncio é uma entrega separada do vídeo.
- **Áudio:** só música liberada para uso comercial.

## Promover

É o botão do aplicativo. Bom para testar com pouco, com menos controle de público
e de relatório. Impulsione só vídeo que já passou do normal da conta.

## Regras que não mudam

- Nada é criado nem ativado pelo pacote. As propostas saem como `rascunho — NÃO
  publicado, NÃO ativado`.
- Sem coluna de receita não há ROAS. O script nunca estima.
