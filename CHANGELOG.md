# Changelog

## 1.2.0

- `/tt-auditoria`: `retencao.py` lê a curva de retenção copiada do aplicativo e
  separa a perda da abertura, do meio e do final. Com `--acao`, mostra quanta
  gente saiu antes de a primeira coisa acontecer. As faixas são nossas.
- `/tt-video`: em vídeo gerado por IA, manda conferir se o prompt ou a imagem
  inicial abre com a cena parada.
- Comando `tt retencao`.

## 1.1.0

Saiu do primeiro teste com uma conta real, de animação sem fala e só com celular.

- `/tt-video`: `visual.py` e `visual.json`, a avaliação do gancho visual para
  vídeo sem fala. São sete itens sobre os dois primeiros segundos, dados por quem
  viu os quadros. Os pesos ainda não foram medidos. O `gancho.py` deixa de ser
  usado nesses vídeos e em legenda de outra língua.
- `/tt-auditoria`: caminho por print para quem só tem o celular, já que o
  aplicativo não exporta as análises.
- `importar.py`: avisa quando há menos de 10 vídeos, porque a ordem pode ser acaso.
- Comando `tt visual`.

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
