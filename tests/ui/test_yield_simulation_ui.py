
import pytest

from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.yield_simulator_page import YieldSimulatorPage


def test_simulador_rentabilidade_exibe_resultados(
    logged_page: Page,
    navbar: NavbarComponent,
    yield_simulator_page: YieldSimulatorPage,
):
    navbar.navegar_para_simulador()

    limites = yield_simulator_page.obter_limites_meses()

    assert limites["min"] == "1"
    assert limites["max"] == "60"

    yield_simulator_page.definir_meses("24")

    yield_simulator_page.calcular_evolucao()

    expect(
        yield_simulator_page.obter_grid_resultados()
    ).to_be_visible(timeout=10000)


@pytest.mark.parametrize("meses", ["1", "60"])
def test_simulador_aceita_limites_de_projecao(
    logged_page: Page,
    navbar: NavbarComponent,
    yield_simulator_page: YieldSimulatorPage,
    meses: str,
):
    navbar.navegar_para_simulador()

    yield_simulator_page.definir_meses(meses)

    yield_simulator_page.calcular_evolucao()

    expect(
        yield_simulator_page.obter_grid_resultados()
    ).to_be_visible(timeout=10000)


def test_simulador_exibe_meses_e_tipos_de_ativos(
    logged_page: Page,
    navbar: NavbarComponent,
    yield_simulator_page: YieldSimulatorPage,
):
    navbar.navegar_para_simulador()

    yield_simulator_page.definir_meses("3")
    yield_simulator_page.calcular_evolucao()

    # Verifica se os três meses foram exibidos
    for numero in range(1, 4):
        expect(
            yield_simulator_page.obter_mes_exibido(numero)
        ).to_be_visible(timeout=10000)

    # Verifica a coluna de total da carteira
    expect(
        yield_simulator_page.obter_total_carteira()
    ).to_be_visible()

    # Verifica os tipos de ativos apresentados
    for ativo in ["Fundo DI", "LCA", "Poupança", "CDB", "Ações Petrobrás"]:
        expect(
            yield_simulator_page.obter_tipo_ativo(ativo)
        ).to_be_visible()
