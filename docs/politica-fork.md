# Política de fork: TikTok, Instagram e YouTube

Os três pacotes são do mesmo autor e dividem um núcleo. Este nasceu do
instagram-agent-skill-br 1.4.0. A política existe para a diferença entre eles
ser decisão, não acidente.

## O núcleo compartilhado

| núcleo | TikTok | Instagram | YouTube |
| --- | --- | --- | --- |
| humanizar e detectar | `tt-humano` | `ig-humano` | `yt-humano` |
| nota de gancho | `tt-video/gancho.py` | `ig-reel/gancho.py` | `yt-roteiro/gancho.py` |
| mapa de batidas | `tt-video/batidas.py` | `ig-reel/batidas.py` | `yt-roteiro/batidas.py` |
| calibragem | `tt-video/calibrar.py` | `ig-reel/calibrar.py` | `yt-roteiro/calibrar.py` |

`gancho.py`, `humanizar.py`, `detectar.py` e `batidas.py` são iguais aos do
Instagram na lógica: mudam só textos e as palavras "vídeo" e "tiktok" nas regras.

## Regras

1. **Correção no núcleo vai para os três.** Se entrou num só, anote no CHANGELOG
   dos outros como pendência.
2. **Divergência precisa de motivo escrito aqui**, com a data.
3. **O léxico é por plataforma.** Não copie o `cliches.json` inteiro.
4. **A calibragem não se transfere.** A nota de gancho ainda não foi medida com
   vídeos de TikTok; faixas de outra rede não valem aqui.
5. **As versões andam separadas.**

## Divergências (22/12/2026)

- `importar.py` lê .xlsx e calcula taxa por view; o de Instagram não. O TikTok
  Studio baixa planilha e nem sempre dá alcance por vídeo.
- `anuncios.py` não tem leitura por API; o de Instagram lê a Graph API da Meta.
- `shop.py` só existe aqui.
