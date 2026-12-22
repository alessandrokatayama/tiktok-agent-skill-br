---
name: tt-perfil
description: >-
  Dá nota de 0 a 100 para um perfil do TikTok numa rubrica de 12 partes e
  reescreve o que perde ponto: nome, bio, link, vídeos fixados, capas e
  playlists. Use quando o usuário disser "otimiza meu perfil", "arruma minha
  bio", "avalia meu TikTok", "por que ninguém me segue", ou colar o perfil e
  perguntar como ele soa.
---

# tt-perfil

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

A pessoa viu um vídeo no Para Você e tocou no seu @. O perfil tem uns três
segundos para responder uma pergunta: tem mais disso aqui, e é pra mim?

## Entrada

Peça print do topo do perfil (nome, @, bio, link, fixados) e das duas primeiras
linhas de vídeos. Basta. Não entre no TikTok no lugar dele.

## Dê a nota

Leia `rubrica.json`: doze itens, 100 pontos, cada um com o que é nota máxima e
como costuma falhar. Pontue com honestidade e some com o script, não no olho:

```bash
python3 pontuar.py exemplo_avaliacao.json
python3 pontuar.py exemplo_avaliacao.json --json
python3 pontuar.py --modelo            # modelo vazio para preencher
```

Ele recusa avaliação incompleta e nota acima do peso. Nota generosa não serve
para nada.

## Depois reescreva, nesta ordem

Em ordem decrescente de pontos perdidos, uma coisa por vez.

**1. O nome** (em negrito, não o @): `{Nome} | {o que faz, em palavras que se
buscam}`. "Bia | Marmita barata", "Contador para MEI". Dê três opções. Avise que
o TikTok limita a frequência de troca de nome e de @.

**2. A bio, 80 caracteres.** É muito menos que no Instagram. Uma frase: para
quem é e o que a pessoa encontra. Sem lista de identidades. Conte os caracteres
e mostre a conta.

**3. Os três fixados.** O vídeo que melhor apresenta a conta, a melhor prova e o
que responde à dúvida mais comum. Não os três com mais views por acaso: viral
fora do assunto traz a pessoa errada.

**4. As capas.** Quatro palavras legíveis em miniatura, no centro, com o mesmo
padrão. A contagem de views cobre o rodapé da capa.

**5. As playlists.** Se a conta tem o recurso, agrupe por pergunta do público:
"Comece aqui", "Marmitas de R$ 10", "Erros".

**6. O link.** Um destino que cumpre o que a bio prometeu. Nem toda conta pode
pôr link clicável: depende do tipo de conta e do número de seguidores. Se não
pode, a bio diz onde achar, e a vitrine do Shop faz esse papel.

Persona de IA diz na bio que é feita com IA. Página de fã diz que não é oficial.

## Saída

```
NOTA DO PERFIL  38/100

  nome               2/12   só o nome, nenhuma palavra que alguém pesquisa
  bio                3/14   três substantivos e um emoji de café
  três fixados       0/12   nada fixado
  ...

BIO NOVA (61/80)
Marmita da semana por menos de R$ 60, sem forno. Terça e quinta.
```

Depois das reescritas, dê a nota de novo e mostre a diferença com honestidade,
incluindo o que reescrita não resolve: vídeo que ainda não existe e frequência.
Passe tudo pelo `/tt-humano`. O usuário edita cada campo.
