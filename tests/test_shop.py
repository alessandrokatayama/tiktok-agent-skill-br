"""TikTok Shop (tt-shop/shop.py): ranking de produtos e conferência do texto."""

import json

import pytest

from conftest import SKILLS, carregar, rodar

shop = carregar("tt-shop/shop.py")
EXEMPLO = SKILLS / "tt-shop" / "exemplo_produtos.tsv"


def sinais(texto, **kw):
    return {a["sinal"]: a["status"] for a in shop.conferir(texto, **kw)["achados"]}


@pytest.mark.parametrize("texto,valor", [("R$ 1.299,90", 1299.9), ("79", 79), ("15%", 15), ("48 mil", 48000),
                                         ("31.000", 31000), ("1,2 mi", 1_200_000), ("", None), ("x", None)])
def test_numeros(texto, valor):
    assert shop.to_num(texto) == (pytest.approx(valor) if valor is not None else None)


def test_ranking_desconta_os_cancelados():
    itens = shop.ranquear(shop.ler(str(EXEMPLO))[0])
    assert itens[0]["produto"] == "Triturador manual"
    assert itens[0]["por_mil_views"] == pytest.approx(57 * 11.98 * 1000 / 48000, abs=0.02)
    assert itens[1]["cancelamento_pct"] == pytest.approx(33.3)


def test_sem_venda_vai_para_o_fim_mesmo_com_comissao_maior():
    itens = shop.ranquear(shop.ler(str(EXEMPLO))[0])
    assert itens[-1]["produto"] == "Mini processador" and itens[-1]["por_mil_views"] is None
    assert itens[-1]["comissao_por_venda"] > itens[0]["comissao_por_venda"]


def test_comissao_invalida_e_ignorada_com_aviso(arquivo):
    itens, avisos = shop.ler(str(arquivo("produto;preco;comissao\nA;10;150\nB;10;5\n")))
    assert [p["produto"] for p in itens] == ["B"] and "fora de 0 a 100" in avisos[0]


def test_sem_coluna_obrigatoria_e_erro(arquivo):
    r = rodar("tt-shop/shop.py", "ranquear", arquivo("produto\tpreco\nA\t10\n"))
    assert r.returncode == 2 and "comissao" in r.stderr


@pytest.mark.parametrize("texto,sinal", [
    ("Esse chá emagrece. #publi", "SAÚDE"), ("Resultado garantido. #publi", "GARANTIA"),
    ("O melhor do Brasil. #publi", "SUPERLATIVO"), ("Corre que é a última unidade. #publi", "URGÊNCIA"),
    ("Só R$ 49 hoje. #publi", "PREÇO FIXO"), ("Olha como ele corta alho.", "PUBLICIDADE")])
def test_sinais(texto, sinal):
    assert sinal in sinais(texto)


def test_nao_se_trata_de_alegacao_de_saude():
    assert "SAÚDE" not in sinais("Não se trata de moda. Ganho comissão.")


def test_persona_de_ia_nao_pode_ter_vivencia():
    texto = "Eu uso todo dia. Ganho comissão."
    assert sinais(texto)["VIVÊNCIA"] == "ATENÇÃO"
    assert sinais(texto, persona_ia=True)["VIVÊNCIA"] == "ERRO"


def test_texto_limpo_e_codigos_de_saida(arquivo):
    limpo = arquivo("Olha o que ele faz com seis dentes de alho. Ganho comissão se você comprar pelo carrinho.")
    r = rodar("tt-shop/shop.py", "conferir", limpo, "--json")
    assert r.returncode == 0 and json.loads(r.stdout)["veredito"] == "SEM SINAIS"
    assert rodar("tt-shop/shop.py", "conferir", arquivo("Cura tudo.")).returncode == 1
