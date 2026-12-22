#!/usr/bin/env python3
"""
shop.py - duas contas que todo afiliado e vendedor do TikTok Shop deveria fazer
antes de gravar: qual produto paga melhor pela mesma view, e se o texto do
vídeo promete o que não pode.

ranquear lê um CSV/TSV com o que você já tem dos seus vídeos com produto:

  produto    preco   comissao  views   vendas  cancelados
  Triturador R$ 79   15%       48 mil  62      5

Só produto, preco e comissao são obrigatórios. Com views e vendas, o ranking é
pela comissão a cada mil views, já sem os pedidos cancelados. Sem elas, só dá
para ordenar pela comissão por venda, e a saída diz isso: comissão alta de
produto que ninguém compra é zero.

conferir lê o roteiro ou a legenda e aponta promessa sem prova, urgência
inventada, alegação de saúde, experiência que uma persona de IA não pode ter e
falta de identificação de publicidade. É uma lista de sinais, não um parecer:
o que ele não aponta também pode estar errado.

Nada aqui estima venda. Número que você não deu não aparece.

Uso
  python3 shop.py ranquear produtos.tsv
  python3 shop.py ranquear produtos.tsv --json
  python3 shop.py conferir roteiro.txt
  python3 shop.py conferir roteiro.txt --persona-ia
"""

import argparse
import csv
import json
import re
import sys
import unicodedata

COLUNAS = {
    "produto": ("produto", "product", "nome", "product_name", "nome_do_produto"),
    "preco": ("preco", "price", "valor", "preco_de_venda"),
    "comissao": ("comissao", "commission", "comissao_pct", "taxa_de_comissao", "commission_rate"),
    "views": ("views", "visualizacoes", "video_views"),
    "vendas": ("vendas", "pedidos", "orders", "itens_vendidos", "items_sold"),
    "cancelados": ("cancelados", "devolvidos", "cancelados_e_devolvidos", "refunds", "reembolsos"),
}
OBRIGATORIAS = ("produto", "preco", "comissao")

PUBLI = re.compile(r"(?i)#?\b(?:publi|publicidade|parceria paga|afiliad[oa]|comissão|comissao|patrocinado|recebidos?)\b")

SINAIS = [
    ("SAÚDE", "ERRO", re.compile(r"(?i)\b(?:cura|curou|curar|emagrece|emagreci|seca barriga|queima gordura|"
                                 r"acaba com (?:a |as |o |os )?(?:dor|dores|ansiedade|insônia|diabetes)|"
                                 r"tratamento (?:de|da|do|para|pra)|substitui (?:o )?remédio|detox)\b"),
     "alegação de saúde. Só com registro e prova do fabricante, e na dúvida fora"),
    ("GARANTIA", "ERRO", re.compile(r"(?i)\b(?:100% garantido|garantido|resultado garantido|nunca (?:quebra|estraga|falha)|"
                                    r"funciona (?:sempre|pra todo mundo|para todo mundo))\b"),
     "promessa absoluta. Diga o que a garantia do vendedor cobre de verdade"),
    ("SUPERLATIVO", "ATENÇÃO", re.compile(r"(?i)\b(?:o|a) (?:melhor|mais barat[oa]|mais vendid[oa]|únic[oa]) (?:do|da|de todo)\b"),
     "superlativo sem fonte. Troque por uma comparação que você consegue mostrar"),
    ("URGÊNCIA", "ATENÇÃO", re.compile(r"(?i)\b(?:últim[oa]s? (?:unidades?|peças?|chance)|só hoje|acaba hoje|"
                                       r"vai (?:acabar|esgotar)|corre que|antes que (?:acabe|esgote|tirem))\b"),
     "urgência. Só fica se for verdade no dia em que o vídeo for ao ar, e vídeo fica no ar por meses"),
    ("PREÇO FIXO", "ATENÇÃO", re.compile(r"R\$\s?\d"),
     "preço dito no vídeo. O preço do Shop muda com cupom e campanha: diga a data ou mande olhar o carrinho"),
]
VIVENCIA = re.compile(r"(?i)\b(?:eu (?:uso|usei|testei|comprei|provei|experimentei)|uso (?:há|faz|todo dia)|"
                      r"(?:comprei|testei|provei|experimentei|usei)\b|mudou a minha|minha (?:pele|casa|cozinha))")


def normalizar(s):
    s = unicodedata.normalize("NFD", str(s or "").strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def to_num(valor):
    """'R$ 1.299,90', '79', '15%', '48 mil', '1,2 mi' viram número."""
    v = str(valor or "").lower().replace("\u00a0", "").replace(" ", "").replace("r$", "").replace("%", "")
    if not v:
        return None
    mult = 1
    for suf, m in (("mil", 1000), ("mi", 1_000_000), ("k", 1000), ("m", 1_000_000)):
        if v.endswith(suf):
            v, mult = v[:-len(suf)], m
            break
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    elif mult == 1 and re.fullmatch(r"\d{1,3}(\.\d{3})+", v):
        v = v.replace(".", "")
    try:
        return float(v) * mult
    except ValueError:
        return None


def ler(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        texto = fh.read()
    primeira = texto.split("\n", 1)[0]
    delim = max("\t;,", key=primeira.count)
    linhas = [l for l in csv.reader(texto.splitlines(), delimiter=delim) if any(c.strip() for c in l)]
    if len(linhas) < 2:
        raise ValueError("preciso de uma linha de cabeçalho e pelo menos um produto")
    cab = [normalizar(c) for c in linhas[0]]
    mapa = {campo: next((i for i, c in enumerate(cab) if c in nomes), None) for campo, nomes in COLUNAS.items()}
    faltando = [c for c in OBRIGATORIAS if mapa[c] is None]
    if faltando:
        raise ValueError("faltam as colunas: " + ", ".join(faltando))
    itens, avisos = [], []
    for n, linha in enumerate(linhas[1:], 2):
        def pega(campo):
            i = mapa[campo]
            return linha[i] if i is not None and i < len(linha) else ""
        nome, preco, taxa = pega("produto").strip(), to_num(pega("preco")), to_num(pega("comissao"))
        if not nome or preco is None or taxa is None:
            avisos.append(f"linha {n}: sem produto, preço ou comissão legível, ignorada")
            continue
        if not 0 < taxa <= 100:
            avisos.append(f"linha {n} ({nome}): comissão de {taxa}% fora de 0 a 100, ignorada")
            continue
        itens.append({"produto": nome, "preco": preco, "comissao_pct": taxa, "views": to_num(pega("views")),
                      "vendas": to_num(pega("vendas")), "cancelados": to_num(pega("cancelados"))})
    if not itens:
        raise ValueError("nenhum produto legível no arquivo")
    return itens, avisos


def ranquear(itens):
    """Com views e vendas vem primeiro, pela comissão a cada mil views; o resto, pela comissão por venda."""
    for p in itens:
        p["comissao_por_venda"] = round(p["preco"] * p["comissao_pct"] / 100, 2)
        p["por_mil_views"] = p["cancelamento_pct"] = None
        if p["vendas"] is not None:
            liquidas = max(p["vendas"] - (p["cancelados"] or 0), 0)
            if p["vendas"] and p["cancelados"] is not None:
                p["cancelamento_pct"] = round(p["cancelados"] * 100 / p["vendas"], 1)
            if p["views"]:
                p["por_mil_views"] = round(liquidas * p["comissao_por_venda"] * 1000 / p["views"], 2)
    return sorted(itens, key=lambda p: (p["por_mil_views"] is None, -(p["por_mil_views"] or 0),
                                        -p["comissao_por_venda"]))


def conferir(texto, persona_ia=False):
    achados = []
    for nome, status, padrao, detalhe in SINAIS:
        m = padrao.search(texto)
        if m:
            achados.append({"sinal": nome, "status": status, "trecho": m.group(0), "detalhe": detalhe})
    m = VIVENCIA.search(texto)
    if m and persona_ia:
        achados.append({"sinal": "VIVÊNCIA", "status": "ERRO", "trecho": m.group(0),
                        "detalhe": "personagem de IA não usou, comprou nem testou nada. Fale do que o produto mostra na tela"})
    elif m:
        achados.append({"sinal": "VIVÊNCIA", "status": "ATENÇÃO", "trecho": m.group(0),
                        "detalhe": "só fica se for verdade: você usou mesmo este produto?"})
    if not PUBLI.search(texto):
        achados.append({"sinal": "PUBLICIDADE", "status": "ERRO", "trecho": "",
                        "detalhe": "não diz que é publicidade ou que você ganha comissão. Diga na fala, na tela ou na "
                                   "1ª linha da legenda, e ligue a divulgação de conteúdo comercial"})
    veredito = ("CORRIGIR" if any(a["status"] == "ERRO" for a in achados) else "REVISAR" if achados else "SEM SINAIS")
    return {"achados": achados, "veredito": veredito}


def br(x, casas=2):
    return "-" if x is None else f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar_ranking(itens, avisos):
    print("\n  TIKTOK SHOP  ·  comissão a cada mil views, sem os cancelados\n")
    for i, p in enumerate(itens, 1):
        print(f"  {i:>2}. {p['produto'][:46]}")
        print(f"      por mil views R$ {br(p['por_mil_views'])}  ·  por venda R$ {br(p['comissao_por_venda'])} "
              f"({br(p['comissao_pct'], 1)}% de R$ {br(p['preco'])})  ·  cancelamento {br(p['cancelamento_pct'], 1)}%")
        if (p["cancelamento_pct"] or 0) >= 15:
            print("      ATENÇÃO: cancelamento alto. Confira prazo, tamanho e avaliações antes de gravar de novo.")
    if any(p["por_mil_views"] is None for p in itens):
        print("\n  Sem views e vendas não dá para saber quem converte: esses ficaram no fim, pela comissão por venda.")
    for a in avisos:
        print(f"  AVISO  {a}")
    print("\n  Números do seu arquivo. Compare vídeos com pelo menos alguns milhares de views.\n")


def main(argv=None):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="TikTok Shop: ranqueia produtos e confere o texto do vídeo.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("ranquear", help="qual produto paga melhor pela mesma view")
    r.add_argument("arquivo")
    r.add_argument("--json", action="store_true")
    c = sub.add_parser("conferir", help="aponta promessa, urgência e publi faltando num texto")
    c.add_argument("arquivo", help="arquivo do roteiro ou legenda, ou - para stdin")
    c.add_argument("--persona-ia", action="store_true", help="a conta é de personagem feito com IA")
    c.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "ranquear":
            itens, avisos = ler(args.arquivo)
            itens = ranquear(itens)
            if args.json:
                print(json.dumps({"produtos": itens, "avisos": avisos}, indent=2, ensure_ascii=False))
            else:
                mostrar_ranking(itens, avisos)
            return 0
        if args.arquivo == "-":
            texto = sys.stdin.read()
        else:
            with open(args.arquivo, encoding="utf-8-sig") as fh:
                texto = fh.read()
    except (OSError, ValueError) as e:
        print(f"não consegui ler: {e}", file=sys.stderr)
        return 2
    a = conferir(texto, args.persona_ia)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        print("\n  CONFERÊNCIA DO TEXTO DE VENDA\n")
        for x in a["achados"]:
            print(f"  {x['status']:<8} {x['sinal']:<12} " + (f"\"{x['trecho']}\": " if x["trecho"] else "") + x["detalhe"])
        print(f"\n  VEREDITO  {a['veredito']}\n")
    return 1 if a["veredito"] == "CORRIGIR" else 0


if __name__ == "__main__":
    sys.exit(main())
