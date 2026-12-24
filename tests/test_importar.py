"""Importador de insights (tt-auditoria/importar.py)."""

import json

import pytest

from conftest import SKILLS, carregar, rodar

importar = carregar("tt-auditoria/importar.py")

CABECALHO = "post\tvisualizacoes\talcance\tcompartilhamentos\tseguidores_ganhos\n"
LINHAS = ("vídeo A\t74.600\t120.000\t128\t320\n"
          "vídeo B\t1.200\t3.000\t2\t1\n"
          "vídeo C\t26.300\t40.000\t71\t90\n")


def test_numeros_como_o_tiktok_mostra():
    assert importar.to_num("4.100") == 4100
    assert importar.to_num("48 mil") == 48000
    assert importar.to_num("1,2 mi") == 1200000
    assert importar.to_num("62%") == 62.0
    assert importar.to_num("") is None


def test_mediana_e_multiplo_e_ranking(arquivo):
    p = arquivo(CABECALHO + LINHAS, nome="insights.tsv")
    r = rodar("tt-auditoria/importar.py", str(p), "--json")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["posts"] == 3
    assert d["mediana_views"] == 26300
    nomes = [x["post"] for x in d["ranqueados"]]
    assert nomes == ["vídeo A", "vídeo C", "vídeo B"]
    assert d["ranqueados"][0]["multiplo"] == pytest.approx(74600 / 26300, rel=0.01)
    assert d["ranqueados"][0]["envios_por_alcance"] == 0.0011


def test_csv_com_virgula_e_colunas_em_ingles(arquivo):
    p = arquivo("title,views,reach,shares\nA,10000,20000,50\nB,5000,8000,10\n",
                nome="insights.csv")
    r = rodar("tt-auditoria/importar.py", str(p), "--json")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["mediana_views"] == 7500
    assert d["ranqueados"][0]["post"] == "A"


def test_sem_coluna_de_views_e_erro(arquivo):
    p = arquivo("post\talcance\nA\t1000\n", nome="sem-views.tsv")
    r = rodar("tt-auditoria/importar.py", str(p))
    assert r.returncode == 2
    assert "visualizações" in r.stderr


def test_saida_em_texto_mostra_a_mediana(arquivo):
    p = arquivo(CABECALHO + LINHAS, nome="insights2.tsv")
    r = rodar("tt-auditoria/importar.py", str(p))
    assert r.returncode == 0
    assert "mediana de 26.300 views" in r.stdout
    assert "vídeo A" in r.stdout


def test_exemplo_insights():
    r = rodar("tt-auditoria/importar.py",
              str(SKILLS / "tt-auditoria" / "exemplo-insights.tsv"), "--json")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["posts"] == 3 and d["mediana_views"] == 26300


# ---------- arquivos do TikTok Studio ----------

def xlsx(caminho, linhas):
    """Um .xlsx mínimo, com texto em sharedStrings e número como número."""
    import zipfile
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    comuns, corpo = [], []
    for r, linha in enumerate(linhas, 1):
        cel = []
        for c, v in enumerate(linha):
            if v is None:
                continue                       # célula vazia não vai para o arquivo
            ref = f"{chr(65 + c)}{r}"
            if isinstance(v, str):
                comuns.append(v)
                cel.append(f'<c r="{ref}" t="s"><v>{len(comuns) - 1}</v></c>')
            else:
                cel.append(f'<c r="{ref}"><v>{v}</v></c>')
        corpo.append(f'<row r="{r}">{"".join(cel)}</row>')
    with zipfile.ZipFile(caminho, "w") as z:
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t>{s}</t></si>" for s in comuns) + "</sst>")
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{''.join(corpo)}</sheetData></worksheet>")
    return caminho


CAB_STUDIO = ["Video title", "Post time", "Total likes", "Total comments", "Total shares", "Total views"]


def test_le_xlsx_do_tiktok_studio(tmp_path):
    p = xlsx(tmp_path / "Content.xlsx", [CAB_STUDIO, ["Bolo de pote", "2026-12-01", 90, 4, 12, 1234],
                                         ["Coxinha", None, 10, 1, 2, 500]])
    posts, mapa = importar.ler(str(p))
    assert [x["views"] for x in posts] == [1234, 500]
    assert posts[0]["post"] == "Bolo de pote" and posts[0]["compartilhamentos"] == 12
    assert posts[1]["data"] == ""


def test_sem_alcance_as_taxas_sao_por_view(tmp_path):
    p = xlsx(tmp_path / "Content.xlsx", [CAB_STUDIO, ["A", "2026-12-01", 90, 4, 10, 1000]])
    r = rodar("tt-auditoria/importar.py", str(p))
    assert r.returncode == 0, r.stderr
    assert "envios/view 0,0100" in r.stdout and "por view" in r.stdout


def test_recusa_o_arquivo_da_visao_geral(arquivo):
    p = arquivo("Date,Video views,Profile views,Likes\n1 de dezembro,1000,20,30\n", nome="Overview.csv")
    r = rodar("tt-auditoria/importar.py", str(p))
    assert r.returncode == 2 and "aba Conteúdo" in r.stderr


def test_xlsx_corrompido_da_erro_claro(arquivo):
    r = rodar("tt-auditoria/importar.py", str(arquivo("nada", nome="x.xlsx")))
    assert r.returncode == 2 and "corrompido" in r.stderr


def test_pautas_aceita_o_xlsx_do_studio(tmp_path):
    p = xlsx(tmp_path / "Content.xlsx", [CAB_STUDIO] + [[f"v{i}", "2026-12-01", 1, 1, 1, v]
                                                        for i, v in enumerate((100, 110, 90, 900))])
    r = rodar("tt-viral/pautas.py", "--de", str(p), "--json")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["fonte"] == "export" and [x["titulo"] for x in d["resultados"]] == ["v3"]


def test_tsv_copiado_de_print_com_celula_vazia_e_amostra_pequena(arquivo):
    p = arquivo("titulo\tvisualizacoes\tcompartilhamentos\tnovos seguidores\nVídeo 1\t1.240\t12\t3\nVídeo 2\t310\t\t\n")
    r = rodar("tt-auditoria/importar.py", str(p))
    assert r.returncode == 0, r.stderr
    assert "AMOSTRA PEQUENA: 2" in r.stdout


def test_dez_videos_nao_levam_o_aviso_de_amostra(arquivo):
    p = arquivo("titulo\tvisualizacoes\n" + "".join(f"V{i}\t{100 + i}\n" for i in range(10)))
    assert "AMOSTRA PEQUENA" not in rodar("tt-auditoria/importar.py", str(p)).stdout
