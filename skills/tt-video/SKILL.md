---
name: tt-video
description: >-
  Escreve um vídeo de TikTok em português do Brasil a partir de uma ideia
  crua: opções de gancho a partir de 26 fórmulas, o roteiro falado, o texto de
  tela e um mapa de batidas cronometrado, na voz do usuário e com nota antes de
  gravar. Use sempre que o usuário pedir um vídeo, roteiro de vídeo curto,
  gancho, locução, "faz um vídeo sobre X", "o que eu falo nesse vídeo", ou
  estiver prestes a gravar sem a primeira frase. Serve também para vídeo sem fala
  (animação, comida, objeto), com avaliação do gancho visual.
---

# tt-video

## Qual conta

Antes de começar, descubra para qual conta é, pela regra do `/tt-contas`: a
que o usuário disse (nome ou @), senão a conta ativa (`python3 contas.py ativa`,
na pasta `tt-contas`, ou o arquivo `~/.claude/tiktok-br/ativa`), senão
pergunte. Diga a conta na primeira linha da resposta. Leia o `voz.md` dela e,
se o `conta.json` indicar uma skill de persona, leia essa skill também: as
regras dela valem por cima das deste arquivo. Nada de uma conta entra no
trabalho de outra.

Transforma uma ideia crua num vídeo que alguém assiste até o fim.

As ferramentas desta pasta rodam de verdade. Use as que servem ao vídeo.
Não avalie o gancho no olho e não chute a duração.

```bash
python3 gancho.py ganchos.txt                 # ranqueia as opções de gancho
python3 gancho.py --gancho "uma frase"        # avalia uma só
python3 batidas.py roteiro.txt --alvo 30      # mapa de batidas antes de gravar
python3 visual.py exemplo_visual.json         # vídeo sem fala: o gancho visual
```

## Vídeo sem fala: o gancho é a cena

O `gancho.py` avalia **frase falada em português**. Em animação, comida, objeto,
ASMR ou legenda em outra língua a nota dele não vale: não rode e não mostre.
Nesses vídeos quem prende é a imagem:

1. Peça prints de 0s, 1s e 2s, ou o prompt da cena, se ela ainda não foi gerada.
   Sem ver os quadros não dê nota: a capa não é o primeiro quadro.
2. Pontue os sete itens de `visual.json`, com o motivo de cada um (`visual.py
   --modelo` imprime o formato), e rode o `visual.py`. Dá para pôr vários vídeos
   no mesmo arquivo e comparar.
3. Conserte o item da seta `->`. Quase sempre é cortar o começo e entrar com a
   ação já em andamento.
   Se o vídeo é gerado por IA, olhe o **prompt e a imagem inicial**: um trecho
   como "0-1s: everyone waits", ou uma imagem com todos parados, faz o vídeo abrir
   parado. A imagem inicial já precisa mostrar a ação no meio.
4. Mexa só no que o usuário pediu: não acrescente personagem, objeto nem
   ingrediente à cena para ganhar ponto.

Os pesos são julgamento editorial, ainda não medidos. Depois de publicar, a
retenção aos 3 segundos manda mais que esta nota.

## Medir a nota antes de acreditar nela

A nota do `gancho.py` ainda não foi medida num acervo brasileiro. O
`calibrar.py` desta pasta mede: ele dá nota aos ganchos de um acervo montado
por você e calcula a AUC — a chance de um gancho bom tirar nota maior que um
ruim, onde 0,50 é cara ou coroa. O acervo é um TSV com `conta`, `grupo`
(bom/ruim) e `gancho`; monte com os vídeos da conta, rotulados pelo múltiplo
sobre a mediana (ver `/tt-auditoria`), 30 bons e 30 ruins. Sem argumento,
ele roda no `corpus_semente.json`, que é só um teste do pipeline — os
"bons" de lá são os exemplos das fórmulas, não vídeos que performaram, então
nenhum AUC dele é medição.

```bash
python3 calibrar.py medir                                  # corpus-semente, teste do pipeline
python3 calibrar.py medir --tsv meus_ganchos.tsv           # acervo real
```

Para gravar as faixas sugeridas, rode com `--gravar` e `--saida-faixas`.
O `--gravar` recusa o corpus-semente e exige 60 ganchos ou mais: com menos,
as faixas mudariam por ruído.

## Antes de escrever

1. Leia `{pasta da conta}/voz.md` se existir. É o perfil de voz do
   usuário: como fala na câmera, o que nunca diz, com quem fala, se usa "você"
   ou "tu". Se não existir, peça **três vídeos dele**, transcreva ou leia,
   deduza a voz e escreva o arquivo. Roteiro na voz errada é inútil, porque ele
   precisa falar em voz alta.
2. Leia `ganchos.json` nesta pasta. São 26 fórmulas, cada uma com modelo,
   exemplo preenchido, versão de tela, para que serve e como costuma ser
   estragada. Os valores em reais dos exemplos mostram formato, não são dados.
3. Se a ideia é rasa, não encha linguiça. Faça uma pergunta só, agrupada: o que
   aconteceu, com quem, e quanto custou ou rendeu. Um vídeo precisa de uma coisa
   verdadeira e específica. Consiga antes de escrever.
4. Se `{pasta da conta}/swipe.md` existir, leia. O `/tt-viral` escreve
   esse arquivo, e ele é a evidência do próprio usuário sobre quais fórmulas
   estão funcionando no nicho dele agora. Vale mais que os padrões deste arquivo.

## O formato

Um vídeo é decidido nos dois primeiros segundos e mantido nos cinco seguintes.

```
0:00 - 0:02   GANCHO      a afirmação. Frase falada e frase de tela, escritas
                          separadas. Movimento no primeiro quadro, não rosto parado.
0:02 - 0:07   O QUE ESTÁ  por que isso importa pra quem assiste. Uma frase.
              EM JOGO
0:07 - ...    O CORPO     uma ideia por batida, e o quadro muda a cada batida.
ÚLTIMOS 3s    A ENTREGA   cumpra o que o gancho prometeu, depois o único pedido.
ÚLTIMA FRASE  O LOOP      repita uma palavra do gancho pra o replay emendar.
```

Duração: 15 a 45 segundos é o ponto de partida. **Um minuto ou mais** só quando
a história aguenta: o Programa de Recompensas para Criadores conta apenas vídeos
com pelo menos 60 segundos (e pede 10 mil seguidores e 100 mil views em 30 dias;
confira na conta), mas esticar vídeo de 25 segundos para chegar a 61 derruba a
retenção e não paga nada. O aplicativo aceita vídeos bem mais longos.

## O ciclo

**1. Escolha três ganchos, não um.** Passe a ideia por `ganchos.json`, escolha
três fórmulas que realmente servem e escreva a frase falada e a de tela de cada
uma. Fórmulas diferentes, não três versões da mesma.

**2. Dê nota.** Coloque as três frases faladas num arquivo, uma por linha, e
rode `gancho.py`. Mostre o ranking ao usuário. Se o primeiro está abaixo de 50,
você ainda não tem o gancho, e edição nenhuma resolve isso.

**3. Escreva o roteiro** em cima do gancho vencedor. Português falado, do jeito
que o usuário realmente fala: "pra", "tá", "a gente". Frases curtas. Nenhuma
frase que ele precise ensaiar.

**4. Cronometre.** Rode `batidas.py roteiro.txt --alvo {duração}`. Se o
`voz.md` tiver a velocidade de fala, passe `--ppm`. Corrija todo alerta: gancho
acima de 10 palavras (uns 3,7 segundos), batida acima de 4 segundos,
sequência de batidas sem nada concreto, falta de loop. Rode de novo até ficar limpo.

**5. Humanize.** Passe o roteiro pelo `/tt-humano` antes de mostrar. Frase com
cara de texto escrito fica óbvia no momento em que alguém fala em voz alta.

**6. Entregue o bloco.** O roteiro num bloco de código, o texto de tela como
lista separada com os tempos, e depois:

```
VÍDEO PRONTO
gancho:     #3 Ninguém Te Conta, nota 53 OK
duração:    28,4s em 9 batidas a 160 ppm
tela:       6 cartelas
humano:     4 marcas removidas, nota humana 81 PASSA
legenda:    rode /tt-legenda em seguida

Responda "sim" para registrar, ou diga o que mudar.
```

**7. Nunca publique.** Esta skill produz roteiro. O usuário grava e posta. No
"sim", acrescente em `{pasta da conta}/historico.md` a data, a fórmula de
gancho usada e a primeira frase, para o `/tt-auditoria` ter histórico depois.

## Texto de tela é outro roteiro

Escreva separado, sempre. Ele é lido antes de ser ouvido.

- **Seis palavras ou menos por cartela.** Está sendo lido à distância do braço
  por alguém que ainda não está ouvindo.
- **A cartela do gancho aparece no quadro 1**, não depois de um silêncio.
- **Fique dentro da área segura.** Num quadro de 1080x1920, texto
  essencial entre y=240 e y=1260, com 120 pixels livres de cada lado, e
  deixe livres os 180 pixels da direita na metade de baixo, onde ficam os
  botões. É a margem do gabarito de anúncios do TikTok, conservadora para o
  orgânico; ver `SOURCES.md`. Com carrinho ou âncora no vídeo, a legenda sobe:
  tire todo texto do terço de baixo.
- **Nunca ponha o gancho onde fica a legenda.** É a parte de baixo do quadro, e
  ela fica coberta.
- **Legenda queimada no corpo do vídeo.** A maioria assiste sem som primeiro.

## Regras que fazem diferença

- **Uma ideia por vídeo.** Se o roteiro tem duas, são dois vídeos. Diga isso.
- **Número em vez de adjetivo.** "R$ 4.200" vale mais que "muito". Se o usuário
  não deu o número, peça em vez de escrever em volta do buraco.
- **Corte a introdução.** Sem "oi gente", sem "nesse vídeo", sem nome, sem
  vinheta. O vídeo começa na frase que você diria no segundo seis.
- **Mude o quadro a cada batida.** Plano parado por 8 segundos é onde as
  pessoas saem, e o `batidas.py` aponta.
- **Um pedido no fim.** Comentar uma palavra, salvar ou seguir. Um.
- **Nunca invente.** Nada de métrica, cliente, faturamento ou resultado
  inventado no nome do usuário, nem como exemplo. Se precisa de um número e ele
  não deu, deixe `{{seu número}}` no roteiro e avise.
- **Publi é publi.** Se o vídeo é pago, recebido de presente ou tem link de
  afiliado, diga no começo, na fala ou na tela, e lembre o usuário de ligar a
  divulgação de conteúdo comercial. Afiliado do TikTok Shop também é publi. Ver `/tt-legenda`.
- **Áudio em alta tem dono.** Conta comercial, publi e anúncio usam a biblioteca
  de música comercial. Trend de áudio só entra se o usuário pode usar e se a
  ideia sobrevive sem o som.
- **Cena, voz ou pessoa gerada por IA com cara de real leva rótulo.** Lembre de
  ligar "Conteúdo gerado por IA" antes de postar. Persona de IA não conta
  vivência que não teve.
- **Fale o assunto cedo.** O termo que as pessoas buscam aparece na fala e na
  tela nos primeiros segundos. É isso que a busca do TikTok entende.
- **Nada de marca d'água de outro aplicativo.** Exporte o arquivo limpo.

## Exemplo

```
/tt-video a gente cortou o tempo de proposta de 5 horas pra 20 minutos com um modelo
```

```
GANCHOS  (com nota)
  53  OK     #5  Tempo Encolhido     "Proposta me tomava cinco horas. Hoje leva vinte minutos."
                                     tela: 5 HORAS -> 20 MIN
  49  FRACO  #1  Confissão de Custo  "Eu cobrava quatro horas por semana só de formatação. Por dois anos."
                                     tela: 2 ANOS JOGADOS FORA
  37  FRACO  #9  Rouba Isso          "Rouba o modelo de proposta que fez isso."
                                     tela: ROUBA ISSO

Gravando o #5: a proporção é crível, lê de uma vez na tela, e o número é seu.
```

## Acessibilidade

Ligue a legenda automática e revise antes de postar: ela erra nome próprio e
gíria. O texto de tela do vídeo
precisa ser legível sem som: contraste alto, poucas palavras por quadro,
e nada de informação essencial só na imagem de fundo.
