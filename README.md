# TikTok Agent Skill BR: skills de TikTok para o Claude, em português

[![Testes](https://github.com/alessandrokatayama/tiktok-agent-skill-br/actions/workflows/testes.yml/badge.svg)](https://github.com/alessandrokatayama/tiktok-agent-skill-br/actions/workflows/testes.yml)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)
![Idioma: português do Brasil](https://img.shields.io/badge/idioma-pt--BR-009c3b.svg)

**Um agente de IA para TikTok que roda no Claude e no Claude Code, feito para o
Brasil.** São dezessete skills que escrevem roteiro com nota de gancho, legenda,
post de fotos e LIVE, escolhem produto do TikTok Shop, dão nota ao perfil,
planejam a semana, leem o arquivo do TikTok Studio e tiram a "cara de ChatGPT" do
texto. Funciona com uma ou várias contas ao mesmo tempo, em qualquer nicho.

Grátis, licença MIT, sem cadastro, sem chave de API, nada para conectar. E nada é
postado sem você.

**Para quem é:** criador de conteúdo, afiliado e vendedor do TikTok Shop, social
media, agência, loja, página temática ou de fã e quem cria personagem com IA.

Da mesma família:
[instagram-agent-skill-br](https://github.com/alessandrokatayama/instagram-agent-skill-br)
e [youtube-agent-skill-br](https://github.com/alessandrokatayama/youtube-agent-skill-br).
Os comandos têm nomes diferentes (`/ig-`, `/yt-`, `/tt-`), então os três convivem.

## Instalar

Cole isto no Claude:

```
https://github.com/alessandrokatayama/tiktok-agent-skill-br

Instala essas skills e confirma que o /tt-video funciona.
```

Ou faça você mesmo, no Claude Code:

```bash
git clone https://github.com/alessandrokatayama/tiktok-agent-skill-br.git
cp -r tiktok-agent-skill-br/skills/tt-* ~/.claude/skills/
```

Ou como plugin:

```
/plugin marketplace add alessandrokatayama/tiktok-agent-skill-br
/plugin install tiktok-agent-br
```

**Claude no navegador:** rode `python3 empacotar.py` e envie os ZIPs da pasta
`dist/` em Personalizar → Skills. Envie pelo menos `tt-contas`, `tt-video` e
`tt-humano`: as outras citam essas três.

**Comando `tt` em qualquer pasta:** dois cliques no `instalar.bat` (Windows) ou
`./instalar.sh` (Mac e Linux). O `./install.sh` só confere o pacote e roda os
testes.

Depois crie a conta com o `/tt-contas` ("cria a conta do @meuperfil") e mande ao
Claude três vídeos seus: "escreve o voz.md dessa conta a partir disso". Toda
skill lê esse arquivo.

## As dezessete skills

| comando | o que faz |
| --- | --- |
| `/tt-contas` | Várias contas no mesmo pacote: uma pasta por conta, com voz, swipe file, histórico e plano separados, e a skill de persona de cada uma. |
| `/tt-video` | Uma ideia vira vídeo. Três ganchos a partir de [26 fórmulas](skills/tt-video/ganchos.json), com nota, depois o roteiro, o texto de tela e o mapa de batidas cronometrado. Vídeo sem fala tem avaliação própria, a do gancho visual. |
| `/tt-viral` | O que está funcionando no seu nicho, ranqueado pelo múltiplo sobre a mediana de cada conta, com o nome da fórmula. |
| `/tt-legenda` | A legenda revisada: o que aparece antes do "mais", termos de busca, cinco hashtags, um pedido e a publi no lugar certo. |
| `/tt-fotos` | Post de fotos (modo foto): a capa, o texto de cada imagem e as artes em 1080x1920. |
| `/tt-live` | Roteiro de LIVE em ciclos, para quem entra no meio, com produto, moderação e o que vira vídeo depois. |
| `/tt-shop` | TikTok Shop: qual produto paga melhor pela mesma view, o vídeo de demonstração e a conferência de promessa e publi. |
| `/tt-perfil` | Nota de 0 a 100 numa [rubrica de 12 partes](skills/tt-perfil/rubrica.json) e a reescrita na ordem do que mais perde ponto. |
| `/tt-plano` | A semana no horário de Brasília, com datas do Brasil e contas para interagir. Exporta para .ics e CSV. |
| `/tt-humano` | O humanizador. Tira travessão, clichê de IA e tradução literal, e dá nota. |
| `/tt-comentario` | Comentários nos vídeos dos outros. Nove tipos. Nunca "🔥🔥🔥". |
| `/tt-resposta` | Os comentários do seu vídeo, separados por valor, e quais viram resposta em vídeo. |
| `/tt-parceria` | Proposta de publi, pedido de amostra, collab e os dois follow-ups. |
| `/tt-reaproveitar` | Um vídeo longo, podcast ou LIVE vira uma semana de vídeos que se sustentam sozinhos. |
| `/tt-auditoria` | Lê o arquivo do TikTok Studio, ou prints do celular, mostra onde as pessoas saem do vídeo e termina no que parar e no que fazer mais. |
| `/tt-anuncios` | CPM, CPC, custo por resultado e ROAS do TikTok Ads Manager, e rascunho de Spark Ads. |
| `/tt-crise` | Severidade, resposta em 1 hora e em 24 horas, e o que nunca fazer. |

## Teste em 1 minuto

Sem conta e sem cadastro, na pasta do repositório (no Windows, `python`):

```bash
python3 tt.py gancho --gancho "Ninguém te conta que seus primeiros 30 vídeos são feitos pra flopar."
python3 tt.py shop ranquear skills/tt-shop/exemplo_produtos.tsv
python3 tt.py importar skills/tt-auditoria/exemplo-insights.tsv
python3 tt.py pautas --exemplo
```

Os exemplos são fictícios e servem para ver o formato da saída.

## O comando tt

```bash
tt verificar                            # confere a instalação e diz o que falta
tt contas criar lia --arroba @lia       # cria, lista, troca e configura contas
tt auditar lia --export Content.xlsx    # o arquivo da aba Conteúdo do TikTok Studio
tt pautas --de coletados.tsv            # os vídeos que explodiram, contra a própria conta
tt shop conferir roteiro.txt            # promessa, urgência e publi faltando
tt visual avaliacao.json                # gancho visual, para vídeo sem fala
tt retencao curva.tsv --acao 1,6        # onde as pessoas saem do vídeo
tt painel --abrir                       # todas as suas contas numa página
tt rotina instalar                      # atualiza pautas e painel toda semana
tt ajuda                                # lista tudo
```

A rotina não baixa nada. Ela relê o arquivo do TikTok Studio e o TSV que você
deixou na pasta da conta.

## Várias contas

```
~/.claude/tiktok-br/
    ativa                 a conta em uso
    contas/
        lia/              conta.json  voz.md  swipe.md  historico.md  plano.md
        cafeaurora/       conta.json  voz.md  plano.md
```

Toda skill usa a conta que você disser, senão a ativa, senão pergunta, e diz na
primeira linha para qual está escrevendo. Conta do tipo **persona** aponta para
uma skill de persona, que vale por cima do pacote: as skills não inventam
vivência para o personagem nem escondem que ele é feito com IA.

## TikTok Shop

```bash
python3 skills/tt-shop/shop.py ranquear skills/tt-shop/exemplo_produtos.tsv
```

```
   1. Triturador manual
      por mil views R$ 14,23  ·  por venda R$ 11,98 (15,0% de R$ 79,90)  ·  cancelamento 8,1%
   2. Potes herméticos (kit)
      por mil views R$ 4,99  ·  por venda R$ 12,90 (10,0% de R$ 129,00)  ·  cancelamento 33,3%
      ATENÇÃO: cancelamento alto. Confira prazo, tamanho e avaliações antes de gravar de novo.
```

O kit paga mais por venda e rende um terço por view, porque vende menos e cancela
mais. Sem views e vendas suas, o script diz que não dá para saber.

O `conferir` lê o roteiro e aponta alegação de saúde, garantia absoluta, urgência,
vivência que uma persona de IA não pode ter e publicidade não identificada. É uma
lista de sinais, não um parecer.

## O humanizador

São 200 palavras e expressões em [`cliches.json`](skills/tt-humano/cliches.json):
cara de redação, vocabulário de IA, tradução literal do inglês e vícios do TikTok
brasileiro ("para de rolar", "fica até o final", "esse vídeo não chegou até você
por acaso"). O `humanizar.py` limpa, o `detectar.py` dá nota em cinco critérios.
O arquivo é para ser editado.

## Letra miúda, que é a parte honesta

- **Estas skills não postam no TikTok.** Elas escrevem; você posta. Automação de
  post, comentário, seguir ou DM viola os termos e derruba conta.
- **O `/tt-viral` lê, não raspa.** Dez contas, em velocidade humana, no seu
  navegador. Nunca pede senha.
- **A nota de gancho não foi medida com vídeos de TikTok.** Ela vem do pacote de
  Instagram. Use para matar gancho fraco antes de gravar e confie na sua retenção
  para o resto. O `calibrar.py` mede com o seu acervo.
- **O humanizador não é detector de IA** nem garante veredito de nenhum. E
  humanizar texto não substitui o rótulo de conteúdo feito com IA.
- **Os nomes das colunas do TikTok Studio e do Ads Manager** foram cobertos por
  sinônimos, sem teste com um arquivo real de conta brasileira. Se o seu não
  abrir, mande a primeira linha numa issue.
- **Nada aqui inventa.** Falta um número? O texto volta com `{{seu número}}`.
- **Regra de plataforma envelhece.** O que foi conferido, o que veio de fonte
  secundária e o que não foi verificado está no [SOURCES.md](SOURCES.md). Não é
  assessoria jurídica nem contábil.

## Testes

Pede Python 3.10 ou mais novo (`requires-python` no `pyproject.toml`). O pytest é
a única dependência, e só para os testes:

```bash
python3 -m pip install pytest
python3 -m pytest tests
```

Eles rodam no GitHub a cada envio, em Linux, Windows e macOS, e usam uma pasta
temporária: nunca mexem no seu `~/.claude`.

## Créditos e licença

Adaptado do
[instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill),
de Jake Schincariol, pela versão brasileira de Alessandro Katayama. O que é igual
e o que diverge entre os três pacotes está em
[docs/politica-fork.md](docs/politica-fork.md).

MIT. Pegue, mude, distribua. Mantenha os dois avisos de copyright do arquivo
[LICENSE](LICENSE).
