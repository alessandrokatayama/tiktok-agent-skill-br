#!/usr/bin/env python3
"""
visual.py - soma e ranqueia o gancho visual: os dois primeiros segundos de um
vídeo sem fala (animação, comida, objeto, ASMR, antes e depois).

O gancho.py avalia frase falada em português. Vídeo sem narração não tem essa
frase, e a nota de lá não vale para ele. Aqui a nota vem de sete itens, em
visual.json, dados por quem viu os quadros (o usuário, ou o Claude olhando os
prints). O script não assiste ao vídeo: só valida, soma, ranqueia e mostra onde
cada um perde mais ponto.

Os pesos são julgamento editorial e não foram medidos. A retenção aos 3
segundos do vídeo publicado vale mais que esta nota.

Uso
  python3 visual.py exemplo_visual.json
  python3 visual.py avaliacao.json --json
  python3 visual.py --modelo             # modelo vazio para preencher
"""

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUBRICA = os.path.join(HERE, "visual.json")


def carregar_itens():
    with open(RUBRICA, encoding="utf-8") as fh:
        return json.load(fh)["items"]


def avaliar(video, itens):
    """Valida e soma um vídeo. ValueError se faltar, sobrar ou estourar nota."""
    if not isinstance(video, dict) or not isinstance(video.get("notas"), dict):
        raise ValueError("cada vídeo precisa de \"nome\" e \"notas\"")
    nome, notas = str(video.get("nome") or "sem nome"), video["notas"]
    erros = [f"item desconhecido: {k}" for k in sorted(set(notas) - {i["id"] for i in itens})]
    linhas = []
    for item in itens:
        ident, peso = item["id"], item["points"]
        v = notas.get(ident)
        nota, motivo = (v.get("nota"), v.get("motivo") or "") if isinstance(v, dict) else (v, "")
        if nota is None:
            erros.append(f"falta a nota de {ident} (0 a {peso})")
        elif isinstance(nota, bool) or not isinstance(nota, (int, float)) or not 0 <= nota <= peso:
            erros.append(f"{ident}: nota {nota!r} fora de 0 a {peso}")
        else:
            linhas.append({"id": ident, "nota": nota, "peso": peso, "motivo": motivo})
    if erros:
        raise ValueError(f"{nome}: " + "; ".join(erros))
    pior = max(linhas, key=lambda l: l["peso"] - l["nota"])
    return {"nome": nome, "total": sum(l["nota"] for l in linhas), "itens": linhas,
            "perde_mais": pior["id"] if pior["nota"] < pior["peso"] else None}


def main(argv=None):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Nota do gancho visual, para vídeo sem fala.")
    ap.add_argument("avaliacao", nargs="?", help="JSON com as notas (ver --modelo)")
    ap.add_argument("--modelo", action="store_true", help="imprime um modelo vazio")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    itens = carregar_itens()
    if args.modelo:
        notas = {i["id"]: {"nota": None, "motivo": ""} for i in itens}
        print(json.dumps({"videos": [{"nome": "", "notas": notas}]}, indent=2, ensure_ascii=False))
        return 0
    if not args.avaliacao:
        print("passe o JSON com as notas, ou use --modelo para ver o formato", file=sys.stderr)
        return 2
    try:
        with open(args.avaliacao, encoding="utf-8-sig") as fh:
            dados = json.load(fh)
        videos = dados.get("videos") if isinstance(dados, dict) else None
        if not isinstance(videos, list) or not videos:
            raise ValueError("o JSON precisa de uma lista \"videos\"")
        ranking = sorted((avaliar(v, itens) for v in videos), key=lambda r: -r["total"])
    except (OSError, ValueError) as e:
        print(f"avaliação inválida: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"medido": False, "videos": ranking}, indent=2, ensure_ascii=False))
        return 0
    print("\n  GANCHO VISUAL  ·  os dois primeiros segundos\n")
    for r in ranking:
        print(f"  {r['total']:>5g}/100  {r['nome']}")
        for l in r["itens"]:
            marca = "->" if l["id"] == r["perde_mais"] else "  "
            print(f"     {marca} {l['id']:<14} {l['nota']:>3g}/{l['peso']:<3} {l['motivo']}")
        print()
    print("  -> é onde o vídeo perde mais ponto. Pesos não medidos: confira na retenção aos 3s.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
