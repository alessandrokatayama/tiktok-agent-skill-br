"""anuncios.py: leitura do export do TikTok Ads Manager, métricas,
ranque e propostas em rascunho. Nenhum teste toca a rede."""

import json

import pytest

from conftest import SKILLS, carregar, rodar

anuncios = carregar("tt-anuncios/anuncios.py")
FIXTURE = SKILLS / "tt-anuncios" / "exemplo_campanhas.tsv"


@pytest.mark.parametrize("texto,esperado", [
    ("R$ 18.000", 18000.0),
    ("1,2 mi", 1_200_000.0),
    ("48 mil", 48000.0),
    ("1.234,56", 1234.56),
    ("0,45", 0.45),
    ("300", 300.0),
    ("1.5k", 1500.0),
    ("", None),
    ("não é número", None),
])
def test_to_num_le_como_o_meta_mostra(texto, esperado):
    assert anuncios.to_num(texto) == esperado


def test_fixture_ficticia_tem_cinco_campanhas():
    campanhas, avisos = anuncios.ler_export(str(FIXTURE))
    assert len(campanhas) == 5
    assert [c["campanha"] for c in campanhas] == [
        "Lançamento — turma de maio",
        "Spark Ads — melhor vídeo do mês",
        "Tráfego — perfil novo",
        "Remarketing — carrinho",
        "Teste — público parecido",
    ]
    # Sem coluna de receita não haveria ROAS; a fixture tem receita.
    assert not any("ROAS" in a for a in avisos)


def test_metricas_da_fixture():
    campanhas, _ = anuncios.ler_export(str(FIXTURE))
    relatorio = {c["campanha"]: c for c in anuncios.analisar(campanhas)}
    lancamento = relatorio["Lançamento — turma de maio"]
    assert lancamento["cpm"] == pytest.approx(25.0)
    assert lancamento["cpc"] == pytest.approx(0.65)
    assert lancamento["custo_por_resultado"] == pytest.approx(19.35)
    assert lancamento["roas"] == pytest.approx(4.13)
    videos = relatorio["Spark Ads — melhor vídeo do mês"]
    assert videos["custo_por_resultado"] == pytest.approx(16.67)
    assert videos["roas"] == pytest.approx(3.6)


def test_ranque_e_por_custo_por_resultado_e_sem_resultado_vai_pro_fim():
    campanhas, _ = anuncios.ler_export(str(FIXTURE))
    relatorio = anuncios.analisar(campanhas)
    assert [c["campanha"] for c in relatorio] == [
        "Spark Ads — melhor vídeo do mês",
        "Lançamento — turma de maio",
        "Remarketing — carrinho",
        "Teste — público parecido",
        "Tráfego — perfil novo",
    ]
    assert [c["posicao"] for c in relatorio] == [1, 2, 3, 4, 5]
    trafego = relatorio[-1]
    assert trafego["custo_por_resultado"] is None
    assert trafego["roas"] is None


def test_sem_receita_nao_ha_roas(arquivo):
    caminho = arquivo("campanha\tgasto\timpressoes\tcliques\tresultados\n"
                      "A\t100\t10000\t100\t10\n", "sem_receita.tsv")
    campanhas, avisos = anuncios.ler_export(str(caminho))
    relatorio = anuncios.analisar(campanhas)
    assert relatorio[0]["roas"] is None
    assert any("ROAS" in a for a in avisos)


def test_colunas_em_ingles_sao_reconhecidas(arquivo):
    caminho = arquivo("campaign\tspend\timpressions\tclicks\tresults\n"
                      "A\t200\t20000\t200\t20\n", "en.tsv")
    campanhas, _ = anuncios.ler_export(str(caminho))
    assert anuncios.analisar(campanhas)[0]["custo_por_resultado"] == pytest.approx(10.0)


def test_export_sem_campanha_ou_gasto_falha(arquivo):
    caminho = arquivo("impressions\tclicks\n1000\t10\n", "ruim.tsv")
    with pytest.raises(ValueError, match="campanha.*gasto"):
        anuncios.ler_export(str(caminho))


def test_linha_com_gasto_ilegivel_e_ignorada_com_aviso(arquivo):
    caminho = arquivo("campanha\tgasto\nA\t100\nB\tnão é número\n",
                      "gasto_ruim.tsv")
    campanhas, avisos = anuncios.ler_export(str(caminho))
    assert [c["campanha"] for c in campanhas] == ["A"]
    assert avisos and "B" in avisos[0]


def test_propor_impulsionar_e_so_rascunho():
    proposta = anuncios.propor_impulsionar(
        "https://www.tiktok.com/@conta/video/123", "R$ 100,00")
    assert proposta["status"] == anuncios.STATUS_RASCUNHO
    assert "NÃO publicado" in proposta["status"]
    assert proposta["verba_total_rs"] == 100.0
    assert proposta["post"].endswith("/video/123")


def test_propor_impulsionar_recusa_verba_ilegivel_ou_zero():
    with pytest.raises(ValueError, match="verba"):
        anuncios.propor_impulsionar("https://www.tiktok.com/@conta/video/9", "nada")
    with pytest.raises(ValueError, match="maior que zero"):
        anuncios.propor_impulsionar("https://www.tiktok.com/@conta/video/9", 0)


def test_propor_campanha_nasce_pausada_e_em_rascunho():
    proposta = anuncios.propor_campanha("Lançamento", "vendas",
                                        verba_total="500",
                                        publico="parecido com compradores")
    assert proposta["status"] == anuncios.STATUS_RASCUNHO
    assert proposta["estado_ao_criar"] == "pausada"
    assert proposta["verba_total_rs"] == 500.0
    assert proposta["verba_diaria_rs"] is None


def test_propor_campanha_exige_nome_objetivo_e_verba():
    with pytest.raises(ValueError, match="nome da campanha"):
        anuncios.propor_campanha("", "vendas", verba_total=100)
    with pytest.raises(ValueError, match="objetivo"):
        anuncios.propor_campanha("X", "", verba_total=100)
    with pytest.raises(ValueError, match="verba"):
        anuncios.propor_campanha("X", "vendas")


def test_cli_analisar_json():
    proc = rodar("tt-anuncios/anuncios.py", "analisar", str(FIXTURE), "--json")
    assert proc.returncode == 0, proc.stderr
    dados = json.loads(proc.stdout)
    assert len(dados["campanhas"]) == 5
    assert dados["campanhas"][0]["campanha"] == "Spark Ads — melhor vídeo do mês"


def test_cli_analisar_texto_mostra_ranque():
    proc = rodar("tt-anuncios/anuncios.py", str(FIXTURE))
    assert proc.returncode == 0, proc.stderr
    assert "por custo por resultado" in proc.stdout
    assert proc.stdout.index("Spark Ads — melhor vídeo do mês") < \
        proc.stdout.index("Tráfego — perfil novo")


def test_cli_propor_impulsionar_imprime_rascunho():
    proc = rodar("tt-anuncios/anuncios.py", "propor-impulsionar",
                 "--post", "https://www.tiktok.com/@conta/video/123",
                 "--verba", "100")
    assert proc.returncode == 0, proc.stderr
    proposta = json.loads(proc.stdout)
    assert proposta["status"] == anuncios.STATUS_RASCUNHO


def test_nao_ha_leitura_por_api():
    texto = (SKILLS / "tt-anuncios" / "anuncios.py").read_text(encoding="utf-8")
    assert "urllib" not in texto and "requests" not in texto


def test_export_do_tiktok_ads_manager(arquivo):
    """Cabeçalho em inglês, como o TikTok exporta, com a linha de total no fim."""
    p = arquivo("Campaign name,Cost,Impressions,Reach,Clicks (destination),Conversions,CPA\n"
                'A,"1,200.00","48,000",31500,1840,62,19.35\nB,300.00,21400,18900,940,18,16.67\n'
                "Total of 2 results,1500.00,69400,50400,2780,80,18.75\n", nome="ads.csv")
    campanhas, _ = anuncios.ler_export(str(p))
    assert [c["campanha"] for c in campanhas] == ["A", "B"]
    r = anuncios.analisar(campanhas)
    assert r[0]["campanha"] == "B" and r[1]["cpc"] == pytest.approx(0.65)
