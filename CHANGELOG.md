# Changelog

## 1.0.0

Primeira versão. Portada do
[instagram-agent-skill-br](https://github.com/alessandrokatayama/instagram-agent-skill-br)
1.4.0, com o que muda no TikTok reescrito.

**Igual ao pacote de Instagram:** nota de gancho, mapa de batidas, calibragem,
humanizador, swipe file, caçador de pautas, várias contas, plano, painel, comando
único e rotina semanal.

**Novo ou reescrito para o TikTok:**

- `/tt-shop`: ranqueia produtos pela comissão a cada mil views, já sem os
  cancelados, e confere promessa, urgência e publi no texto (`shop.py`).
- `/tt-live`: roteiro em ciclos, para quem entra no meio.
- `/tt-parceria`: publi, amostra e collab, no lugar das DMs do Instagram.
- `/tt-fotos`: modo foto em 1080x1920, com a área segura do TikTok.
- `/tt-auditoria`: lê o .xlsx e o .csv do TikTok Studio sem instalar nada,
  calcula taxa por view quando não há alcance e recusa o arquivo da Visão geral.
- `/tt-anuncios`: colunas do TikTok Ads Manager e rascunho de Spark Ads. A
  leitura pela API da Meta saiu.
- `/tt-legenda`: corte menor, aviso do limite dos agendadores, carrinho do
  TikTok Shop como pedido.
- `/tt-perfil`: rubrica nova, com bio de 80 caracteres, playlists e transparência.
- Léxico do humanizador com 8 vícios do TikTok brasileiro.
