# SOURCES.md — fontes das regras de plataforma e lei

Cada regra de plataforma ou lei que o pacote usa, com a fonte e o quanto ela foi
conferida. Regra envelhece: se algo aqui contradiz o que o TikTok mostra na sua
tela, o TikTok está certo. Consultas de **22/12/2026**, salvo indicação.

## Confirmado em página oficial do TikTok

- **Rótulo de IA** (`tt-legenda`, `tt-video`, `tt-shop`): é obrigatório em
  conteúdo gerado por IA com imagem, áudio ou vídeo realista; rotular não reduz a
  distribuição; usar imagem de menor ou de pessoa comum sem permissão é proibido
  mesmo com rótulo.
  https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content
- **Divulgação de conteúdo comercial** (`tt-legenda`): obrigatória para promover
  marca, produto ou serviço, inclusive o próprio; "Sua marca" gera o rótulo de
  conteúdo promocional, "Conteúdo de marca" gera o de parceria paga; não muda
  depois de publicado; não afeta a distribuição.
  https://support.tiktok.com/en/business-and-creator/creator-and-business-accounts/promoting-a-brand-product-or-service
- **Anúncios** (`tt-anuncios`, `tt-video`): a área segura muda com o formato e
  com o tamanho da legenda; o gabarito está na página.
  https://ads.tiktok.com/help/article/video-ads-specifications?lang=en

## Confirmado em fonte secundária

- **Cinco hashtags por post** (`tt-legenda`): notado a partir de agosto de 2025
  por usuários e pela imprensa. Na data da reportagem, o TikTok não tinha
  confirmado oficialmente.
  https://www.socialmediatoday.com/news/tiktok-implements-five-hashtag-limit-per-post/757857/
- **2.200 caracteres na legenda de vídeo e até 35 fotos por post, em ferramenta
  de agendamento** (`tt-legenda`, `tt-fotos`): documentação da HubSpot, que dá
  4.000 para post de fotos.
  https://knowledge.hubspot.com/pt/social/create-and-publish-tiktok-social-posts
- **Área segura em 1080x1920** (`tt-video`, `tt-fotos`): 240 px em cima, 660 px
  embaixo, 120 px dos lados e uma coluna de 180 px à direita na parte de baixo.
  Medida no gabarito oficial de anúncios baixado em 11/11/2026. É para anúncio;
  no orgânico a interface cobre menos.
  https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs
- **Programa de Recompensas para Criadores** (`tt-video`): 10 mil seguidores, 100
  mil views em 30 dias, só vídeos de 60 segundos ou mais. A página não cita
  documento oficial.
  https://cut.pro/pt-BR/blog/programa-recompensas-tiktok-quanto-paga-2026

- **Exportar as análises só pelo computador** (`tt-auditoria`): o aplicativo não
  tem a opção, e conta pessoal geralmente não exporta. Consulta de 24/12/2026.
  https://www.sozee.ai/resources/export-tiktok-analytics-data/

## As fontes não concordam

- **Seguidores para ser afiliado do TikTok Shop** (`tt-shop`): um guia diz 1.000
  seguidores, 18 anos e 28 dias de conta; outro diz que as fontes citam mil, dois
  mil ou nenhum mínimo. Vale o que aparece no aplicativo.
  https://ghostshorts.com/pt-br/blog/tiktok-shop-brasil-guia-completo-para-criadores-2026
  e https://viniensina.com.br/tiktok-shop-afiliado/
- **Idade mínima para abrir LIVE** (`tt-live`): um guia brasileiro diz 16 anos e
  1.000 seguidores; não achamos a página oficial com o número. A skill orienta a
  conferir no aplicativo.
  https://www.nuvemshop.com.br/blog/como-fazer-live-no-tiktok/

## Herdado do pacote de Instagram, conferido lá em 06/12/2026

- **Guia do CONAR** de maio de 2026: publicidade identificada sem precisar abrir
  o texto, e afiliado conta.
  https://cesconbarrieu.com.br/marketing-de-influencia-conar/
- **Sorteio** de empresa depende de autorização prévia (Lei 5.768/1971).

## Não verificado

- **Faixas do `retencao.py`** (30 pontos na abertura, 3 por segundo no meio, final
  duas vezes mais rápido que o meio): escolha nossa, sem medição.
- **Pesos do gancho visual** (`tt-video/visual.json`): julgamento editorial nosso,
  sem medição.
- **Corte da legenda em 90 caracteres**: estimativa conservadora nossa. Meça no
  seu celular e use `--corte`.
- **4.000 caracteres na legenda de vídeo pelo aplicativo**: número corrente, sem
  página oficial aberta.
- **Bio de 80 caracteres, regra do link clicável na bio, limite de troca de nome
  e de DM para quem não segue** (`tt-perfil`, `tt-parceria`).
- **Idade de 18 anos para receber presentes na LIVE** (`tt-live`).
- **Creative Center, Creator Search Insights e aba de inspiração do Studio**
  (`tt-viral`): existência e nome das telas não foram reabertos.
- **Nomes exatos das colunas do TikTok Studio e do TikTok Ads Manager**: os
  scripts reconhecem vários sinônimos em português e inglês, mas não foram
  testados com um arquivo real baixado de uma conta brasileira.

Isto não é assessoria jurídica nem contábil.
