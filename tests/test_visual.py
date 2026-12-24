"""Gancho visual, para vídeo sem fala (tt-video/visual.py e visual.json)."""

import json

import pytest

from conftest import SKILLS, carregar, ler_json, rodar

visual = carregar("tt-video/visual.py")
ITENS = ler_json("tt-video/visual.json")["items"]
EXEMPLO = SKILLS / "tt-video" / "exemplo_visual.json"


def cheio():
    return {i["id"]: i["points"] for i in ITENS}


def test_rubrica_soma_100():
    assert sum(cheio().values()) == 100 and len(cheio()) == 7


def test_exemplo_ranqueia_e_aponta_onde_perde():
    d = json.loads(rodar("tt-video/visual.py", str(EXEMPLO), "--json").stdout)
    assert [v["total"] for v in d["videos"]] == [81, 37]
    assert d["videos"][1]["perde_mais"] == "acontecimento"
    assert d["medido"] is False


def test_nota_maxima_nao_aponta_nada():
    r = visual.avaliar({"nome": "x", "notas": cheio()}, ITENS)
    assert r["total"] == 100 and r["perde_mais"] is None


@pytest.mark.parametrize("muda", [{"som": 11}, {"som": -1}, {"som": None}, {"som": True}, {"som": "8"}, {"brilho": 3}])
def test_nota_invalida_e_recusada(muda):
    with pytest.raises(ValueError):
        visual.avaliar({"nome": "x", "notas": {**cheio(), **muda}}, ITENS)


def test_modelo_vazio_e_recusado_ate_ser_preenchido(arquivo):
    m = rodar("tt-video/visual.py", "--modelo")
    r = rodar("tt-video/visual.py", str(arquivo(m.stdout, nome="m.json")))
    assert r.returncode == 2 and "falta a nota" in r.stderr


@pytest.mark.parametrize("texto", ["nada", "[]", "{}", '{"videos": []}', '{"videos": [3]}'])
def test_json_errado_da_erro_claro(arquivo, texto):
    r = rodar("tt-video/visual.py", str(arquivo(texto, nome="e.json")))
    assert r.returncode == 2 and "avaliação inválida" in r.stderr and "Traceback" not in r.stderr
