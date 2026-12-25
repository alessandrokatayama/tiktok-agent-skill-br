"""Curva de retenção (tt-auditoria/retencao.py)."""

import json

import pytest

from conftest import SKILLS, carregar, rodar

ret = carregar("tt-auditoria/retencao.py")
CURVA = [(0, 100), (1, 77), (2, 63), (5, 53), (8, 47), (18, 36), (20, 25)]


def nomes(d):
    return [a[0] for a in d["achados"]]


def test_abertura_lenta_e_final_longo():
    d = ret.analisar(CURVA, 1.6)
    assert (d["perda_abertura"], d["perda_meio"], d["perda_final"]) == (37, 27, 11)
    assert d["saiu_antes_da_acao"] == pytest.approx(31.4)
    assert nomes(d) == ["ABERTURA", "AÇÃO TARDE", "FINAL LONGO"]


def test_curva_boa_nao_acusa_nada():
    assert ret.analisar([(0, 100), (2, 85), (10, 70), (18, 62), (20, 60)], 0)["achados"] == []


def test_queda_no_meio():
    assert nomes(ret.analisar([(0, 100), (2, 85), (18, 25), (20, 20)])) == ["MEIO"]


def test_exemplo_com_comentario_e_cabecalho():
    r = rodar("tt-auditoria/retencao.py", str(SKILLS / "tt-auditoria" / "exemplo_retencao.tsv"), "--json")
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["aos_2s"] == 66


def test_virgula_decimal_com_tab_e_aviso_de_amostra(arquivo):
    p = arquivo("0\t100%\n1,5\t70,5%\n3\t60%\n10\t50%\n")
    r = rodar("tt-auditoria/retencao.py", str(p), "--acao", "1,5", "--views", "225")
    assert r.returncode == 0 and "29,5 pontos" in r.stdout and "AMOSTRA PEQUENA: 225" in r.stdout


@pytest.mark.parametrize("texto", ["1\t90\n2\t80\n3\t70\n9\t60\n", "0\t100\n9\t60\n", "0\t100\n1\t90\n1\t80\n9\t60\n",
                                   "0\t100\n1\tx\n5\t80\n9\t60\n", "0\t100\n1\t90\n2\t80\n3\t70\n", "a\tb\nc\td\n0\t100\n"])
def test_curva_invalida_da_erro_claro(arquivo, texto):
    r = rodar("tt-auditoria/retencao.py", str(arquivo(texto)))
    assert r.returncode == 2 and "não consegui ler a curva" in r.stderr and "Traceback" not in r.stderr


def test_acao_fora_do_video():
    with pytest.raises(ValueError):
        ret.analisar(CURVA, 25)
