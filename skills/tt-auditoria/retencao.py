#!/usr/bin/env python3
"""
retencao.py - lê a curva de retenção de um vídeo e diz onde as pessoas saem: na
abertura, no meio ou no final.

O TikTok não exporta a curva. No aplicativo, abra a análise do vídeo, arraste o
botão embaixo do gráfico e copie o segundo e a porcentagem de uns 6 a 10 pontos:

  segundo   retencao
  0         100%
  1         77%
  2         63%
  5         53%
  18        36%
  20        25%

Entre dois pontos o valor é uma linha reta. Ponto lido no olho, no print, é
aproximado, e a resposta deve dizer isso. O 0 e o último segundo são obrigatórios.

Com --acao, o segundo em que a primeira ação do vídeo começa, a saída mostra
quanta gente foi embora antes dela.

As faixas usadas para apontar o problema são nossas, não do TikTok: compare o
vídeo com os outros da mesma conta. Curva mostra onde saíram, não prova o porquê.

Uso
  python3 retencao.py exemplo_retencao.tsv
  python3 retencao.py curva.tsv --acao 1,6 --views 225
  python3 retencao.py curva.tsv --json
"""

import argparse
import csv
import json
import sys

FINAL = 0.10            # o "final" é o último décimo do vídeo
VIEWS_MINIMAS = 1000    # abaixo disso a saída avisa que a amostra é pequena


def numero(texto):
    return float(str(texto).strip().replace("%", "").replace("s", "").replace(",", "."))


def ler(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        texto = fh.read()
    delim = "\t" if "\t" in texto else ";" if ";" in texto else ","
    pontos, cabecalho = [], False
    for n, linha in enumerate(csv.reader(texto.splitlines(), delimiter=delim), 1):
        campos = [c for c in linha if c.strip()]
        if not campos or campos[0].lstrip().startswith("#"):
            continue
        try:
            if len(campos) != 2:
                raise ValueError
            pontos.append((numero(campos[0]), numero(campos[1])))
        except ValueError:
            if not pontos and not cabecalho:
                cabecalho = True                           # uma linha de cabeçalho, no máximo
                continue
            raise ValueError(f"linha {n}: esperava segundo e porcentagem") from None
    pontos.sort()
    if len(pontos) < 4:
        raise ValueError("preciso de pelo menos 4 pontos da curva")
    if pontos[0][0] != 0:
        raise ValueError("falta o ponto do segundo 0")
    if len({s for s, _ in pontos}) != len(pontos):
        raise ValueError("há dois valores para o mesmo segundo")
    if any(s < 0 or not 0 <= p <= 200 for s, p in pontos) or pontos[0][1] <= 0:
        raise ValueError("porcentagem fora do esperado")
    return pontos


def em(pontos, segundo):
    """Retenção num segundo, por linha reta entre os pontos vizinhos."""
    for (s0, p0), (s1, p1) in zip(pontos, pontos[1:]):
        if s0 <= segundo <= s1:
            return p0 + (p1 - p0) * (segundo - s0) / (s1 - s0)
    raise ValueError(f"o segundo {segundo:g} está fora da curva")


def analisar(pontos, acao=None):
    duracao = pontos[-1][0]
    if duracao < 5:
        raise ValueError("vídeo com menos de 5 segundos: a divisão em partes não faz sentido")
    corte = duracao * (1 - FINAL)
    r2, rf, fim = em(pontos, 2), em(pontos, corte), pontos[-1][1]
    ini = pontos[0][1]
    d = {"duracao": duracao, "aos_2s": round(r2, 1), "aos_3s": round(em(pontos, 3), 1), "no_final": fim,
         "perda_abertura": round(ini - r2, 1), "perda_meio": round(r2 - rf, 1), "perda_final": round(rf - fim, 1),
         "por_segundo": {"abertura": round((ini - r2) / 2, 1), "meio": round((r2 - rf) / (corte - 2), 1),
                         "final": round((rf - fim) / (duracao - corte), 1)}}
    if acao is not None:
        if not 0 <= acao <= duracao:
            raise ValueError("--acao precisa estar dentro do vídeo")
        d["acao"], d["saiu_antes_da_acao"] = acao, round(ini - em(pontos, acao), 1)
    ritmo, achados = d["por_segundo"], []
    if d["perda_abertura"] >= 30:
        achados.append(["ABERTURA", f"{br(d['perda_abertura'])} pontos saem nos 2 primeiros segundos. "
                                    "Comece com a ação já acontecendo, e com som"])
    if acao is not None and acao > 0.5:
        achados.append(["AÇÃO TARDE", f"a ação começa em {br(acao)} s, e {br(d['saiu_antes_da_acao'])} pontos "
                                      "já saíram antes dela"])
    if ritmo["meio"] >= 3:
        achados.append(["MEIO", f"perde {br(ritmo['meio'])} pontos por segundo no corpo. Falta mudança a cada batida"])
    if d["perda_final"] >= 5 and ritmo["final"] >= 2 * max(ritmo["meio"], 0.5):
        achados.append(["FINAL LONGO", f"{br(d['perda_final'])} pontos saem depois de {br(corte)} s. "
                                       "A entrega já passou: termine antes"])
    d["achados"] = achados
    return d


def br(x):
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def main(argv=None):
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Diz onde as pessoas saem do vídeo, pela curva de retenção.")
    ap.add_argument("arquivo", help="TSV ou CSV com segundo e porcentagem")
    ap.add_argument("--acao", help="segundo em que a primeira ação do vídeo começa")
    ap.add_argument("--views", type=int, help="visualizações do vídeo, para o aviso de amostra")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        d = analisar(ler(args.arquivo), numero(args.acao) if args.acao else None)
    except (OSError, ValueError) as e:
        print(f"não consegui ler a curva: {e}", file=sys.stderr)
        return 2
    d["amostra_pequena"] = args.views is not None and args.views < VIEWS_MINIMAS
    if args.json:
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return 0
    ps = d["por_segundo"]
    print(f"\n  RETENÇÃO  ·  {br(d['duracao'])} s  ·  aos 2s {br(d['aos_2s'])}%  ·  aos 3s {br(d['aos_3s'])}%"
          f"  ·  no final {br(d['no_final'])}%\n")
    for nome, chave in (("abertura (0 a 2 s)", "abertura"), ("meio", "meio"), ("final (último décimo)", "final")):
        print(f"  {nome:<23} perde {br(d['perda_' + chave]):>5} pontos   {br(ps[chave]):>5} por segundo")
    print()
    for nome, texto in d["achados"]:
        print(f"  -> {nome}: {texto}.")
    if not d["achados"]:
        print("  Nenhuma queda fora do comum. Compare com os outros vídeos da conta.")
    if d["amostra_pequena"]:
        print(f"\n  AMOSTRA PEQUENA: {args.views} views. Trate como pista e confirme nos próximos vídeos.")
    print("\n  Faixas nossas, não do TikTok. A curva mostra onde saíram, não prova o porquê.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
