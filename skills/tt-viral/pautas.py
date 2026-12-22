#!/usr/bin/env python3
"""pautas.py - os vídeos que explodiram, contra o normal da própria conta.

View bruta mede o tamanho da conta. Um vídeo de 96 mil numa conta que costuma
fazer 11 mil é um sinal; um vídeo de 240 mil numa conta que costuma fazer 180
mil, não. Esta ferramenta procura os vídeos recentes que estouraram o próprio
normal, calcula o múltiplo de cada um e mostra os que explodiram, com a
fórmula do gancho e os traços que se repetem entre eles. É pauta e embalagem
que o público quer agora.

Não há scraping nem API aqui. As ferramentas oficiais do TikTok mostram o que
está em alta, mas nenhuma diz quanto cada vídeo superou a própria conta. O
fluxo é manual, e é essa lacuna que o /tt-viral cobre:

  1. Ache os vídeos na busca do TikTok, no TikTok Creative Center (Tendências)
     ou na aba de inspiração do TikTok Studio.
  2. Anote, para cada vídeo, a conta, os seguidores, a mediana de views
     recentes daquela conta, as views do vídeo e o gancho (a primeira frase).
  3. Rode este script com o TSV coletado. Ele ranqueia pelo múltiplo, dá
     nome à fórmula do gancho e mostra o que se repete.

O export do TikTok Studio também entra, como segunda opção: o script
detecta o formato pelo cabeçalho e, nesse caso, usa o importar.py para
calcular a mediana da própria conta a partir do export.

Uso
  python3 pautas.py --de coletados.tsv                  # TSV no formato do swipe.py
  python3 pautas.py --de coletados.tsv --min-multiplo 5 --dias 30
  python3 pautas.py --de insights.csv                   # export do TikTok Studio
  python3 pautas.py --de coletados.tsv --conta lia      # grava pautas.md na pasta da conta
  python3 pautas.py --de coletados.tsv --json
  python3 pautas.py --exemplo                           # fixture fictícia, teste do pipeline

Formato do TSV coletado (separado por TAB, com cabeçalho):

    conta         seguidores  mediana  views   gancho
    @confeitaria_ana  48 mil   11 mil   96 mil  Ninguém te conta que os 20 primeiros vídeos flopam

`mediana` é a view do meio dos últimos vídeos daquela conta, olhada na mão.
Sem ela, volta-se a ranquear por seguidores, que é o que esta skill existe
para evitar. O script aceita números do jeito que o TikTok mostra:
"48 mil", "1,2 mi", "412k", "400.000". Linhas começadas por # são comentários.
"""

import argparse
import csv
import datetime
import json
import os
import re
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
EXEMPLO = os.path.join(HERE, "exemplo_coletados.tsv")
GANCHOS = os.path.join(HERE, "..", "tt-video", "ganchos.json")
SEMENTE = "SEMENTE — exemplo fictício, teste do pipeline, não medição"

sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tt-auditoria"))
try:
    import importar  # noqa: E402
except Exception:  # tt-auditoria não está junto: só o TSV coletado funciona
    importar = None

try:
    import swipe  # noqa: E402
    TEM_SWIPE = True
except Exception:  # pautas.py copiado sem o swipe.py: cai na reserva mínima
    swipe = None
    TEM_SWIPE = False

FORMATOS = {"vídeo": "vídeo", "vídeos": "vídeo", "carrossel": "fotos", "fotos": "fotos",
            "carousel": "fotos", "imagem": "fotos", "foto": "fotos",
            "image": "fotos", "photo": "fotos", "photos": "fotos"}


def br(x, casas=0):
    if x is None:
        return "-"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mil(n):
    if n is None:
        return "-"
    return br(n / 1e6, 1) + " mi" if n >= 1e6 else br(n / 1e3, 1) + " mil" if n >= 1e3 else br(n)


def parse_data(texto):
    """DD/MM/AAAA ou AAAA-MM-DD, com ou sem hora, ou a data como número do
    Excel. None se não der para parsear."""
    v = (texto or "").strip()
    if re.fullmatch(r"\d{5}(\.\d+)?", v):
        return datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v)))
    v = re.split(r"[ T]", v)[0]
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.datetime.strptime(v, fmt).date()
        except ValueError:
            continue
    return None


def normalizar_formato(valor):
    v = importar.normalizar(valor) if importar else re.sub(
        r"[^a-z0-9]+", "_", (valor or "").strip().lower()).strip("_")
    return FORMATOS.get(v, v or None)


# ---------------------------------------------------------------- fórmulas

def carregar_formulas(caminho=GANCHOS):
    """As 26 fórmulas do tt-video/ganchos.json, na ordem de classificação.
    None se o tt-video não estiver junto: sem léxico inventado, sem fórmula."""
    try:
        with open(caminho, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception:
        return None
    by_id = {h["id"]: h for h in d["hooks"]}
    order = d.get("classify_order") or sorted(by_id)
    return [(by_id[i]["id"], by_id[i]["name"], re.compile(by_id[i]["match"], re.IGNORECASE))
            for i in order if i in by_id]


def classificar(texto, formulas):
    for fid, nome, padrao in formulas or []:
        if padrao.search(texto or ""):
            return fid, nome
    return None, "sem fórmula"


# ---------------------------------------------------------------- detecção

def _normalizar(s):
    """Igual a importar.normalizar: minúsculas, sem acento, _ no lugar de
    qualquer outra coisa. Local para a detecção não depender do importar."""
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def _detectar_delimitador(caminho):
    if caminho.lower().endswith(".tsv"):
        return "\t"
    try:
        with open(caminho, encoding="utf-8-sig") as fh:
            amostra = fh.read(4096)
        return csv.Sniffer().sniff(amostra, delimiters=",;\t").delimiter
    except (OSError, csv.Error):
        return ","


def detectar(caminho):
    """'coletados' se o cabeçalho tem mediana (TSV do swipe.py); 'export' se
    tem views/visualizações sem mediana (TikTok Studio); None se nenhum."""
    if caminho.lower().endswith(".xlsx"):
        if importar is None:
            return None
        linhas = [l for l in importar.ler_linhas(caminho) if any(str(c).strip() for c in l)]
        if not linhas:
            return None
        cabecalho = [str(c) for c in linhas[0]]
    else:
        with open(caminho, encoding="utf-8-sig") as fh:
            for linha in fh:
                if linha.strip() and not linha.lstrip().startswith("#"):
                    cabecalho = next(csv.reader([linha], delimiter=_detectar_delimitador(caminho)))
                    break
            else:
                return None
    norm = [_normalizar(c) for c in cabecalho]
    de_views = importar.SINONIMOS["views"] if importar else ("views", "visualizacoes")
    if not any(c in de_views for c in norm):
        return None
    return "coletados" if "mediana" in norm else "export"


# ---------------------------------------------------------------- coletados

def analisar_coletados(caminho, formulas):
    """Ranqueia o TSV coletado. Reusa o swipe.py quando presente (a mesma
    leitura, o mesmo múltiplo, a mesma nota de gancho); sem ele, uma reserva
    mínima que só calcula o múltiplo e a fórmula, e avisa."""
    if TEM_SWIPE:
        linhas = swipe.read_rows(caminho)
        analisado = swipe.analyse(linhas, formulas)
        videos = analisado["videos"]
        avisos = []
        if analisado.get("baseline") != "mediana da conta":
            avisos.append("alguns vídeos não tinham mediana: o múltiplo deles usou o número de seguidores")
        if getattr(swipe, "HOOK_FALLBACK", False):
            avisos.append("tt-video não está junto: a nota do gancho é a reserva simplificada do swipe.py")
        return videos, avisos
    linhas = ler_coletados_minimo(caminho)
    for r in linhas:
        base = r.get("median") or r.get("followers") or 0
        r["baseline"] = base
        r["outlier"] = round(r["views"] / base, 2) if base else None
        r["formula_id"], r["formula"] = classificar(r["hook"], formulas)
        r["hook_score"], r["hook_verdict"] = None, None
    videos = sorted(linhas, key=lambda r: -(r["outlier"] or 0))
    return videos, ["swipe.py não está junto: ranking mínimo, só o múltiplo e a fórmula, sem nota de gancho"]


def ler_coletados_minimo(caminho):
    """Reserva de swipe.read_rows(): só existe para o pautas.py copiado sem
    o swipe.py. Lê o mesmo TSV (conta, seguidores, mediana, views, gancho)."""
    cols = {"conta": "account", "perfil": "account", "seguidores": "followers",
            "mediana": "median", "visualizacoes": "views", "visualizações": "views",
            "gancho": "hook", "data": "data", "data_publicacao": "data",
            "publicado": "data", "formato": "formato"}
    raw = open(caminho, encoding="utf-8-sig").read()
    linhas = [l for l in raw.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    if not linhas:
        return []
    cab = [cols.get(c.strip().lower(), c.strip().lower()) for c in linhas[0].split("\t")]
    if "views" not in cab or "hook" not in cab:
        cab, corpo = ["account", "followers", "views", "hook"], linhas
    else:
        corpo = linhas[1:]
    out = []
    for linha in corpo:
        cel = linha.split("\t")
        cel += [""] * (len(cab) - len(cel))
        r = dict(zip(cab, [c.strip() for c in cel]))
        r["views"] = importar.to_num(r.get("views")) if importar else _to_num(r.get("views")) or 0
        for k in ("followers", "median"):
            r[k] = importar.to_num(r.get(k)) if importar else _to_num(r.get(k))
        if r["views"] and r.get("hook"):
            out.append(r)
    return out


def _to_num(value):
    v = (value or "").strip().lower().replace(" ", "")
    if not v:
        return None
    mult = 1
    if v.endswith(("mil", "k")):
        mult, v = 1000, re.sub(r"(mil|k)$", "", v)
    elif v.endswith(("mi", "m")):
        mult, v = 1_000_000, re.sub(r"(mi|m)$", "", v)
    digitos = re.sub(r"[^\d.,]", "", v)
    try:
        return float(digitos.replace(".", "").replace(",", ".")) * mult if digitos else None
    except ValueError:
        return None


def resultados_coletados(videos):
    res = []
    for r in videos:
        data = parse_data(r.get("data") or "")
        res.append({"conta": r.get("account", ""), "titulo": r.get("hook", ""),
                    "views": r["views"], "mediana": r.get("baseline"),
                    "multiplo": r.get("outlier"), "idade_dias": None, "data": data,
                    "formato": normalizar_formato(r.get("formato")),
                    "formula": r.get("formula"), "formula_id": r.get("formula_id"),
                    "nota_gancho": r.get("hook_score"), "veredito_gancho": r.get("hook_verdict")})
    return res


# ---------------------------------------------------------------- export

def resultados_export(caminho, formulas):
    posts, mapa = importar.ler(caminho)
    for p in posts:
        p["data"] = parse_data(p.get("data") or "")
    a = importar.auditar(posts)
    res = []
    for p in a["ranqueados"]:
        fid, nome = classificar(p.get("post") or "", formulas)
        res.append({"conta": "", "titulo": p.get("post") or "(sem título)",
                    "views": p["views"], "mediana": a["mediana_views"],
                    "multiplo": p.get("multiplo"), "idade_dias": None, "data": p.get("data"),
                    "formato": normalizar_formato(p.get("formato")),
                    "formula": nome, "formula_id": fid,
                    "nota_gancho": None, "veredito_gancho": None})
    return res, a["mediana_views"], "formato" in mapa, any(p["data"] for p in posts)


# ---------------------------------------------------------------- comum

def em_comum(resultado):
    """As fórmulas que mais se repetem entre os vídeos que explodiram."""
    contagem = {}
    for r in resultado:
        if r["formula"] and r["formula"] != "sem fórmula":
            contagem[r["formula"]] = contagem.get(r["formula"], 0) + 1
    ordem = sorted(contagem.items(), key=lambda x: -x[1])
    return {"formulas": ordem,
            "sem_formula": sum(1 for r in resultado if r["formula"] == "sem fórmula")}


def filtrar(resultado, formato, dias, min_multiplo, hoje, tem_formato, tem_datas):
    """Aplica os filtros que dão para aplicar; o que não dá, vira aviso e
    não filtra (nunca some em silêncio)."""
    avisos = []
    if formato != "todos" and not tem_formato:
        avisos.append("sem coluna de formato no arquivo: o filtro --formato não pode ser aplicado; ranqueando tudo")
    if dias is not None and not tem_datas:
        avisos.append("sem datas parseáveis no arquivo: o filtro --dias não pode ser aplicado; sem limite de idade")
    out = []
    for r in resultado:
        if r["multiplo"] is None or r["multiplo"] < min_multiplo:
            continue
        if formato != "todos" and tem_formato and r["formato"] != formato:
            continue
        if r.get("data") is not None:
            r["idade_dias"] = (hoje - r["data"]).days
        if dias is not None and tem_datas and r.get("idade_dias") is not None and r["idade_dias"] > dias:
            continue
        out.append(r)
    return out, avisos


# ---------------------------------------------------------------- saída

def render(fonte, res, comum, avisos, dias, formato, min_multiplo, mediana, semente, out=None):
    out = out or sys.stdout
    titulo = "PAUTAS  ·  " + ("SEMENTE" if semente else ("TSV COLETADO" if fonte == "coletados" else "EXPORT"))
    print(f"\n  {titulo}  ·  {len(res)} vídeo(s) acima de {br(min_multiplo, 1)}x"
          + (f" nos últimos {dias} dias" if dias else "")
          + (f"  ·  mediana de {mil(mediana)} views" if mediana else ""), file=out)
    if semente:
        print(f"  {SEMENTE}", file=out)
    for a in avisos:
        print(f"  aviso: {a}", file=out)
    if not res:
        print("\n  Nenhum vídeo estourou o próprio normal com esses filtros. Tente --dias maior, "
              "--min-multiplo 2, ou colete mais vídeos.", file=out)
        return
    print(f"\n    {'múlt.':>6} {'views':>9} {'normal':>9} {'idade':>6}  título  ·  conta", file=out)
    for r in res[:25]:
        idade = f"{r['idade_dias']}d" if r.get("idade_dias") is not None else "-"
        print(f"    {br(r['multiplo'], 1):>5}x {mil(r['views']):>9} {mil(r['mediana']):>9} {idade:>6}  "
              f"{r['titulo'][:62]}  ·  {r['conta'][:24]}", file=out)
        if r["formula"] and r["formula"] != "sem fórmula":
            nota = f"  ·  nota do gancho {r['nota_gancho']:.0f}" if r.get("nota_gancho") is not None else ""
            print(f"    {'':>34}fórmula: {r['formula']}{nota}", file=out)
    if comum["formulas"] or comum["sem_formula"]:
        print("\n  O QUE SE REPETE ENTRE OS QUE EXPLODIRAM", file=out)
        if comum["formulas"]:
            print("    fórmulas: " + ", ".join(f"{n} ({k})" for n, k in comum["formulas"][:5]), file=out)
        if comum["sem_formula"]:
            print(f"    sem fórmula: {comum['sem_formula']} de {len(res)}. Leia esses na mão: é ali que se "
                  "esconde a fórmula que você ainda não tem.", file=out)
    print("\n  Isto é o que já funcionou para uma conta, não o que está em alta no nicho: use o assunto e a\n"
          "  embalagem como ponto de partida, nunca o título copiado. Molde repetido é a regra de conteúdo\n"
          "  inautêntico. Amostra pequena é evidência, não prova: colete mais antes de acreditar.", file=out)


def para_markdown(fonte, res, comum, dias, min_multiplo, mediana, semente, hoje):
    lin = ["# Pautas", "",
           f"Gerado em {hoje.strftime('%d/%m/%Y')} a partir de "
           + ("um TSV coletado na mão (busca, Creative Center ou TikTok Studio)." if fonte == "coletados"
              else "um export do TikTok Studio."),
           f"{len(res)} vídeo(s) acima de {br(min_multiplo, 1)}x o normal da própria conta"
           + (f", últimos {dias} dias." if dias else ".")]
    if mediana:
        lin.append(f"Mediana de {mil(mediana)} views.")
    if semente:
        lin += ["", SEMENTE]
    lin.append("")
    for r in res[:25]:
        lin.append(f"- {br(r['multiplo'], 1)}x · {r['titulo']} · {r['conta']} · {mil(r['views'])} views"
                   + (f" · fórmula: {r['formula']}" if r["formula"] and r["formula"] != "sem fórmula" else ""))
    if comum["formulas"]:
        lin += ["", "Fórmulas que se repetem: " + ", ".join(f"{n} ({k})" for n, k in comum["formulas"][:5])]
    return "\n".join(lin) + "\n"


ERRO_SEM_ARQUIVO = (
    "falta o arquivo: passe --de coletados.tsv (o TSV que você preencheu com os vídeos que achou na "
    "busca ou no Creative Center: conta, seguidores, mediana, views, gancho) ou --de insights.csv (o arquivo "
    "da aba Conteúdo do TikTok Studio). Sem arquivo, rode --exemplo "
    "para testar o pipeline com dados fictícios."
)


def main():
    ap = argparse.ArgumentParser(description="Os vídeos que explodiram, contra o normal da própria conta.")
    ap.add_argument("--de", help="TSV coletado (conta, seguidores, mediana, views, gancho) ou export do TikTok Studio")
    ap.add_argument("--conta", help="grava pautas.md na pasta desta conta")
    ap.add_argument("--formato", choices=["vídeo", "fotos", "todos"], default="todos")
    ap.add_argument("--dias", type=int, default=None, help="idade máxima do post (só quando há datas; padrão: sem limite)")
    ap.add_argument("--min-multiplo", type=float, default=3.0, help="quantas vezes o normal da conta (padrão 3)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--saida", help="grava a saída neste caminho, em vez de só imprimir")
    ap.add_argument("--exemplo", action="store_true", help="usa a fixture fictícia, teste do pipeline")
    a = ap.parse_args()

    if not a.de and not a.exemplo:
        print(ERRO_SEM_ARQUIVO, file=sys.stderr)
        sys.exit(2)
    caminho = EXEMPLO if a.exemplo else os.path.expanduser(a.de)
    semente = bool(a.exemplo)
    if not os.path.exists(caminho):
        print(f"arquivo não encontrado: {caminho}", file=sys.stderr)
        sys.exit(2)

    fonte = detectar(caminho)
    if fonte is None:
        print("não reconheci o arquivo: precisa da coluna de views (export) ou de mediana (TSV coletado).",
              file=sys.stderr)
        sys.exit(2)
    if fonte == "export" and importar is None:
        print("este arquivo é um export do TikTok Studio, mas o tt-auditoria não está junto.", file=sys.stderr)
        sys.exit(2)

    formulas = carregar_formulas()
    avisos = []
    if formulas is None:
        avisos.append("tt-video não está junto (ganchos.json): as fórmulas ficam como 'sem fórmula'; "
                      "copie a pasta tt-video junto para dar nome a elas")
    hoje = datetime.date.today()
    if fonte == "coletados":
        videos, avisos_coletados = analisar_coletados(caminho, formulas)
        avisos += avisos_coletados
        resultado = resultados_coletados(videos)
        mediana = None
        tem_formato = any(r["formato"] for r in resultado)
        tem_datas = any(r["data"] is not None for r in resultado)
    else:
        try:
            resultado, mediana, tem_formato, tem_datas = resultados_export(caminho, formulas)
        except (OSError, ValueError) as e:
            print(f"não consegui importar: {e}", file=sys.stderr)
            sys.exit(2)
    res, avisos_filtro = filtrar(resultado, a.formato, a.dias, a.min_multiplo, hoje, tem_formato, tem_datas)
    avisos += avisos_filtro
    comum = em_comum(res)

    payload = {"semente": semente, "fonte": fonte, "arquivo": caminho,
               "conta": a.conta or None, "mediana_views": mediana,
               "min_multiplo": a.min_multiplo, "formato": a.formato, "dias": a.dias,
               "total_posts": len(resultado), "resultados": [dict(r, data=r["data"].isoformat()
               if r.get("data") else None) for r in res],
               "em_comum": comum, "avisos": avisos}
    if semente:
        payload["aviso_semente"] = SEMENTE

    if a.json:
        saida_texto = json.dumps(payload, ensure_ascii=False, indent=1)
    else:
        import io
        buf = io.StringIO()
        render(fonte, res, comum, avisos, a.dias, a.formato, a.min_multiplo, mediana, semente, out=buf)
        saida_texto = buf.getvalue()
    if a.saida:
        with open(os.path.expanduser(a.saida), "w", encoding="utf-8") as fh:
            fh.write(saida_texto)
        print(f"gravado em {a.saida}", file=sys.stderr)
    elif a.json:
        print(saida_texto)
    else:
        sys.stdout.write(saida_texto)
    if a.conta:
        nome = None
        try:
            sys.path.insert(0, os.path.join(HERE, "..", "tt-contas"))
            import contas  # noqa: E402
            nome = contas.resolver(a.conta)
            pasta = contas.pasta(nome) if nome else None
        except Exception:
            pasta = None
        if not nome or not pasta or not os.path.isdir(pasta):
            print(f"conta \"{a.conta}\" não encontrada. Crie com: contas.py criar {a.conta}", file=sys.stderr)
            sys.exit(2)
        with open(os.path.join(pasta, "pautas.md"), "w", encoding="utf-8") as fh:
            fh.write(para_markdown(fonte, res, comum, a.dias, a.min_multiplo, mediana, semente, hoje))
        print(f"pautas.md gravado em {os.path.join(pasta, 'pautas.md')}", file=sys.stderr)


if __name__ == "__main__":
    main()
