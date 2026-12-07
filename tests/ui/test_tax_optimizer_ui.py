"""
INTEGRANTE 6: Otimizador Fiscal de Resgate (TaxSimulator.jsx - US04)
"""
import pytest
from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage
from pages.tax_optimizer_page import TaxOptimizerPage


@pytest.fixture
def carteira_com_ativos(logged_page: Page, navbar: NavbarComponent, portfolio_page: PortfolioPage):
    """O resgate exige ativos na carteira: cadastra dois aportes e remove ao final."""
    navbar.navegar_para_carteira()
    portfolio_page.aceitar_alertas_de_confirmacao()
    cadastros = [("CDB", "500", "10.00", "400", "900"), ("Poupança", "3000", "1.00", "60", "600")]
    for ativo, qtd, preco, dias, plan in cadastros:
        portfolio_page.cadastrar_aporte(ativo=ativo, quantidade=qtd, preco=preco, dias_inv=dias, dias_plan=plan)
        expect(portfolio_page.obter_linha_por_ativo_e_prazo(ativo, dias, plan)).to_be_visible(timeout=10000)
    yield logged_page
    navbar.navegar_para_carteira()
    for ativo, _, _, dias, plan in cadastros:
        linha = portfolio_page.obter_linha_por_ativo_e_prazo(ativo, dias, plan)
        if linha.count() > 0:
            portfolio_page.excluir_linha(linha)
            expect(linha).to_have_count(0, timeout=10000)


def test_simulacao_exibe_tabela_de_resgate(
    carteira_com_ativos: Page,
    navbar: NavbarComponent,
    tax_optimizer_page: TaxOptimizerPage,
):
    """Digita o valor desejado e valida a tabela de recomendação."""
    navbar.navegar_para_otimizador_fiscal()
    tax_optimizer_page.simular_resgate("1000")

    expect(tax_optimizer_page.tabela_resultado).to_be_visible(timeout=10000)
    expect(tax_optimizer_page.linhas_resultado.first).to_be_visible()


def test_melhor_opcao_destacada_na_primeira_linha(
    carteira_com_ativos: Page,
    navbar: NavbarComponent,
    tax_optimizer_page: TaxOptimizerPage,
):
    """A opção de menor IR aparece primeiro, com o badge MELHOR OPÇÃO."""
    navbar.navegar_para_otimizador_fiscal()
    tax_optimizer_page.simular_resgate("1000")

    expect(tax_optimizer_page.badge_melhor_opcao).to_have_count(1, timeout=10000)
    expect(tax_optimizer_page.badge_melhor_opcao).to_contain_text("MELHOR OPÇÃO")
    expect(tax_optimizer_page.primeira_linha()).to_contain_text("MELHOR OPÇÃO")


def test_resgate_sem_valor_nao_e_submetido(
    logged_page: Page,
    navbar: NavbarComponent,
    tax_optimizer_page: TaxOptimizerPage,
):
    """Sem valor informado o navegador bloqueia o envio e nenhuma tabela aparece."""
    navbar.navegar_para_otimizador_fiscal()
    tax_optimizer_page.simular_resgate("")

    assert tax_optimizer_page.valor_resgate_invalido()
    expect(tax_optimizer_page.tabela_resultado).not_to_be_visible()
