#!/usr/bin/env python3
"""
importar.py - lê as análises exportadas do TikTok Studio e calcula o que a
/tt-auditoria precisa, sem colar print: múltiplo sobre a mediana da conta,
envios por view e seguidores por view, ranqueados por múltiplo.

Formato esperado: o arquivo da aba Conteúdo do TikTok Studio no computador
(tiktok.com/tiktokstudio, Análises, Conteúdo, Baixar dados), em .xlsx ou .csv,
ou um CSV/TSV montado na mão com os números de cada vídeo. O arquivo da aba
Visão geral NÃO serve: ele tem uma linha por dia, não por vídeo, e o script
recusa em vez de calcular errado.

Os nomes das colunas podem estar em português ou inglês, com ou sem acento.
Só a coluna de visualizações é obrigatória; as outras, quando faltam, ficam
em branco e o script avisa.

  Colunas reconhecidas (qualquer uma das formas):
    post:         video title, titulo do video, post, titulo, legenda, link, id
    data:         post time, data, data de publicacao
    visualizacoes: video views, total views, visualizacoes, views
    curtidas:     total likes, likes, curtidas
    comentarios:  total comments, comments, comentarios
    compartilhamentos: total shares, shares, compartilhamentos, envios
    salvamentos:  favorites, saves, salvamentos, favoritos
    alcance:      reached audience, publico alcancado, alcance, reach
    seguidores_ganhos: new followers, novos seguidores, seguidores ganhos
    retencao_3s:  retencao_3s, retention_3s (em %, lida na curva do vídeo)
    tempo_medio:  average watch time, tempo medio
    assistiu_tudo_pct: watched full video, assistiram ate o fim (em %)
    para_voce_pct: for you, para voce (% do tráfego que veio do Para Você)
    duracao:      duration, duracao (segundos)

O TikTok nem sempre dá o público alcançado por vídeo no arquivo. Quando a
coluna de alcance falta, as taxas são calculadas por view, e a saída diz isso.

Números são lidos como o TikTok mostra: "4.100", "48 mil", "1,2 mi", "62%".
A mediana é da própria conta, nunca de outra.

Uso
  python3 importar.py Content.xlsx
  python3 importar.py conteudo.csv --json
  python3 importar.py conteudo.csv --saida auditoria.json
"""

import argparse
import csv
import json
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

SINONIMOS = {
    "post": ("video_title", "titulo_do_video", "post", "titulo", "title", "legenda", "caption",
             "video", "video_link", "link", "url", "id"),
    "data": ("post_time", "data_de_publicacao", "data_da_publicacao", "horario_da_publicacao",
             "data_publicacao", "publicado", "publicado_em", "data", "date"),
    "views": ("video_views", "total_views", "total_de_visualizacoes", "visualizacoes_do_video",
              "visualizacoes", "views", "vv"),
    "curtidas": ("total_likes", "total_de_curtidas", "likes", "curtidas"),
    "comentarios": ("total_comments", "total_de_comentarios", "comments", "comentarios"),
    "compartilhamentos": ("total_shares", "total_de_compartilhamentos", "compartilhamentos",
                          "shares", "envios"),
    "salvamentos": ("salvamentos", "saves", "salvos", "favorites", "favoritos", "add_to_favorites"),
    "alcance": ("reached_audience", "publico_alcancado", "alcance", "reach"),
    "seguidores_ganhos": ("seguidores_ganhos", "novos_seguidores", "new_followers",
                          "followers_gained"),
    "retencao_3s": ("retencao_3s", "retencao_3", "retencao", "retention_3s"),
    "tempo_medio": ("average_watch_time", "avg_watch_time", "tempo_medio",
                    "tempo_medio_de_exibicao", "tempo_medio_de_visualizacao"),
    "assistiu_tudo_pct": ("watched_full_video", "assistiram_ate_o_fim", "assistiu_o_video_completo",
                          "assistiu_tudo"),
    "para_voce_pct": ("for_you", "para_voce", "fyp"),
    "duracao": ("duration", "duracao"),
    "formato": ("formato", "format", "tipo"),
}
TEXTO = ("post", "formato", "data")
VISAO_GERAL = ("profile_views", "visualizacoes_do_perfil")


def normalizar(s):
    s = unicodedata.normalize("NFD", (s or "").strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def _separadores(v, mult):
    """Decide qual é o separador decimal e devolve o número como texto com ponto.

    Regras, na ordem:
    - com vírgula e ponto: o que vier por último é o decimal
      ("1.234,56" brasileiro e "1,234.56" inglês dão 1234.56);
    - só vírgula: "1,234" e "12,500,000" (grupos de 3, sem zero à esquerda,
      sem sufixo) são milhar inglês; o resto ("0,45", "18,2", "1,2 mi") é
      decimal brasileiro;
    - só ponto: "1.234" e "1.500.000" (grupos de 3, sem sufixo) são milhar
      brasileiro; o resto ("0.45", "1.5k") é decimal.
    O caso ambíguo "1.500" fica como milhar, que é o formato brasileiro;
    em planilha .xlsx o número já vem pronto. Um export em inglês sempre traz vírgula de milhar.
    """
    if "," in v and "." in v:
        if v.rfind(",") > v.rfind("."):
            return v.replace(".", "").replace(",", ".")
        return v.replace(",", "")
    if "," in v:
        if mult == 1 and re.fullmatch(r"[1-9]\d{0,2}(,\d{3})+", v):
            return v.replace(",", "")
        return v.replace(",", ".")
    if "." in v and mult == 1 and re.fullmatch(r"\d{1,3}(\.\d{3})+", v):
        return v.replace(".", "")
    return v


def to_num(value):
    """Número como o TikTok mostra, em português ou inglês: '4.100',
    '1,234', '48 mil', '1,2 mi', '62%'."""
    if isinstance(value, (int, float)):
        return float(value)
    v = (value or "").strip().lower().replace(" ", "").replace("\u00a0", "")
    if not v:
        return None
    if v.endswith("%"):
        try:
            return float(v[:-1].replace(",", "."))
        except ValueError:
            return None
    mult = 1
    if v.endswith(("mil", "k")):
        mult, v = 1000, re.sub(r"(mil|k)$", "", v)
    elif v.endswith(("mi", "m")):
        mult, v = 1_000_000, re.sub(r"(mi|m)$", "", v)
    v = re.sub(r"[^\d.,]", "", v)
    if not re.search(r"\d", v):
        return None
    try:
        return float(_separadores(v, mult)) * mult
    except ValueError:
        return None


def mapear_colunas(cabecalho):
    norm = [normalizar(str(c)) for c in cabecalho]
    mapa = {}
    for campo, sinonimos in SINONIMOS.items():
        for i, c in enumerate(norm):
            if c in sinonimos:
                mapa[campo] = i
                break
    return mapa


def detectar_delimitador(caminho):
    if caminho.lower().endswith(".tsv"):
        return "\t"
    with open(caminho, encoding="utf-8-sig") as fh:
        amostra = fh.read(4096)
    try:
        return csv.Sniffer().sniff(amostra, delimiters=",;\t").delimiter
    except csv.Error:
        return ","


def ler_xlsx(caminho):
    """Primeira planilha do .xlsx como lista de linhas, só com a biblioteca padrão."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    try:
        with zipfile.ZipFile(caminho) as z:
            nomes = z.namelist()
            comuns = []
            if "xl/sharedStrings.xml" in nomes:
                raiz = ET.fromstring(z.read("xl/sharedStrings.xml"))
                comuns = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in raiz.iter(ns + "si")]
            folhas = sorted((n for n in nomes if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                            key=lambda n: int(re.search(r"\d+", n).group()))
            if not folhas:
                raise ValueError("o .xlsx não tem planilha")
            folha = ET.fromstring(z.read(folhas[0]))
    except (zipfile.BadZipFile, ET.ParseError):
        raise ValueError("o arquivo .xlsx está corrompido ou não é uma planilha") from None
    linhas = []
    for row in folha.iter(ns + "row"):
        linha = []
        for c in row.iter(ns + "c"):
            letras = re.match(r"[A-Z]+", c.get("r") or "")
            if letras:
                col = 0
                for ch in letras.group():
                    col = col * 26 + ord(ch) - 64
                linha += [""] * (col - 1 - len(linha))
            tipo, v = c.get("t"), c.find(ns + "v")
            if tipo == "inlineStr":
                valor = "".join(t.text or "" for t in c.iter(ns + "t"))
            elif v is None or v.text is None:
                valor = ""
            elif tipo == "s":
                valor = comuns[int(v.text)]
            elif tipo in ("str", "b", "e"):
                valor = v.text
            else:                                  # número: devolve o valor, sem passar pelo to_num
                valor = float(v.text)
            linha.append(valor)
        linhas.append(linha)
    return linhas


def ler_linhas(caminho):
    if caminho.lower().endswith(".xlsx"):
        return ler_xlsx(caminho)
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        return list(csv.reader(fh, delimiter=detectar_delimitador(caminho)))


def ler(caminho):
    linhas = ler_linhas(caminho)
    linhas = [l for l in linhas if any(str(c).strip() for c in l)]
    if not linhas:
        raise ValueError("arquivo vazio")
    mapa = mapear_colunas(linhas[0])
    if "post" not in mapa and any(normalizar(str(c)) in VISAO_GERAL for c in linhas[0]):
        raise ValueError("este é o arquivo da aba Visão geral, com uma linha por dia. "
                         "Baixe o da aba Conteúdo, que tem uma linha por vídeo")
    if "views" not in mapa:
        raise ValueError("não achei a coluna de visualizações (views/visualizações)")
    posts = []
    for linha in linhas[1:]:
        linha = linha + [""] * (len(linhas[0]) - len(linha))
        views = to_num(linha[mapa["views"]])
        if views is None:
            continue
        p = {"views": views}
        for campo, i in mapa.items():
            if campo == "views":
                continue
            p[campo] = str(linha[i]).strip() if campo in TEXTO else to_num(linha[i])
        posts.append(p)
    if not posts:
        raise ValueError("nenhuma linha com visualizações válida")
    return posts, mapa


def auditar(posts):
    views = sorted(p["views"] for p in posts)
    mediana = statistics.median(views)
    base = "alcance" if any(p.get("alcance") for p in posts) else "views"
    for p in posts:
        p["multiplo"] = round(p["views"] / mediana, 2) if mediana else None
        alc = p.get(base)
        p["envios_por_alcance"] = round(p["compartilhamentos"] / alc, 4) if alc and p.get("compartilhamentos") is not None else None
        p["seguidores_por_alcance"] = round(p["seguidores_ganhos"] / alc, 4) if alc and p.get("seguidores_ganhos") is not None else None
    ranqueados = sorted(posts, key=lambda p: (-(p["multiplo"] or 0),
                                              -(p["envios_por_alcance"] or 0)))
    return {"posts": len(posts), "mediana_views": mediana, "base_taxas": base,
            "ranqueados": ranqueados}


def br(n):
    if n is None:
        return "-"
    if isinstance(n, float) and n != int(n):
        return f"{n:.2f}".replace(".", ",")
    return f"{int(n):,}".replace(",", ".")


def taxa(n):
    """Taxa por alcance ou por view com vírgula decimal, como o resto do pacote."""
    return "-" if n is None else f"{n:.4f}".replace(".", ",")


def render(a, faltando, out=sys.stdout):
    print(f"\n  AUDITORIA  ·  {a['posts']} posts  ·  mediana de {br(a['mediana_views'])} views\n", file=out)
    print("  POR MÚLTIPLO (views / mediana da conta)", file=out)
    por = "alcance" if a.get("base_taxas") == "alcance" else "view"
    for p in a["ranqueados"]:
        nome = (p.get("post") or "(sem título)")[:44]
        mult = f"{p['multiplo']:.1f}".replace(".", ",") if p["multiplo"] is not None else "-"
        print(f"  {mult:>6}x  {br(p['views']):>10} views  "
              f"envios/{por} {taxa(p['envios_por_alcance']):>6}  "
              f"seg/{por} {taxa(p['seguidores_por_alcance']):>6}  {nome}",
              file=out)
    if por == "view":
        print("\n  Sem coluna de alcance: as taxas acima são por view.", file=out)
    if faltando:
        print("\n  Sem coluna para: " + ", ".join(faltando) +
              " — essas métricas ficaram em branco. Baixe de novo com elas, ou copie dos prints do aplicativo.", file=out)
    if len(a["ranqueados"]) < 10:
        print(f"\n  AMOSTRA PEQUENA: {len(a['ranqueados'])} vídeo(s). A ordem acima pode ser acaso; "
              "não descarte tema nem formato só por ela.", file=out)
    print(file=out)


def main():
    ap = argparse.ArgumentParser(description="Importa as análises do TikTok Studio e ranqueia por múltiplo.")
    ap.add_argument("arquivo", help="XLSX, CSV ou TSV do TikTok Studio (aba Conteúdo)")
    ap.add_argument("--saida", help="grava o resultado completo em JSON UTF-8")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        posts, mapa = ler(args.arquivo)
    except (OSError, ValueError) as e:
        print(f"não consegui importar: {e}", file=sys.stderr)
        sys.exit(2)
    a = auditar(posts)
    faltando = [c for c in ("compartilhamentos", "seguidores_ganhos", "retencao_3s")
                if c not in mapa]
    if args.saida:
        with open(args.saida, "w", encoding="utf-8") as fh:
            json.dump(a, fh, indent=2, ensure_ascii=False)
        print(f"gravado em {args.saida}", file=sys.stderr)
    if args.json:
        print(json.dumps(a, indent=2, ensure_ascii=False))
    else:
        render(a, faltando)


if __name__ == "__main__":
    main()
