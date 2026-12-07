import random
from playwright.sync_api import Page, expect

from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage


def test_cadastrar_novo_aporte_carteira(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Cadastra um aporte e confere que a linha aparece na tabela."""
    navbar.navegar_para_carteira()

    dias_inv = "0"
    dias_plan = "365"

    portfolio_page.cadastrar_aporte(
        ativo="Poupança",
        quantidade="2500.00",
        preco="1.00",
        dias_inv=dias_inv,
        dias_plan=dias_plan,
    )

    linha = portfolio_page.obter_linha_por_ativo_e_prazo(
        "Poupança", dias_inv, dias_plan
    )
    expect(linha).to_be_visible(timeout=5000)
    expect(linha).to_contain_text("Poupança")

# ---------------------------------------------------------------------
# INTEGRANTE 4: exclusão de ativos e métricas consolidadas (US02)
# ---------------------------------------------------------------------
def test_excluir_ativo_da_carteira(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Exclui um ativo e valida a redução imediata da tabela."""
    navbar.navegar_para_carteira()
    portfolio_page.aceitar_alertas_de_confirmacao()

    portfolio_page.cadastrar_aporte(
        ativo="CDB", quantidade="100", preco="10.00", dias_inv="7", dias_plan="77"
    )
    linha = portfolio_page.obter_linha_por_ativo_e_prazo("CDB", "7", "77")
    expect(linha).to_be_visible(timeout=10000)

    total_inicial = portfolio_page.total_de_ativos_listados()
    portfolio_page.excluir_linha(linha)

    expect(portfolio_page.linhas_tabela_carteira).to_have_count(
        max(total_inicial - 1, 1), timeout=10000
    )
    expect(
        portfolio_page.obter_linha_por_ativo_e_prazo("CDB", "7", "77")
    ).to_have_count(0)


def test_exclusao_recalcula_patrimonio_total(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """O card de Patrimônio Atual deve ser recalculado após a exclusão."""
    # Prazo aleatório para não colidir com aportes de outras execuções
    dias_inv = str(random.randint(100, 199))
    dias_plan = str(random.randint(400, 499))

    navbar.navegar_para_carteira()
    portfolio_page.aceitar_alertas_de_confirmacao()
    portfolio_page.aguardar_carteira_carregada()

    patrimonio_antes = portfolio_page.obter_patrimonio_total()

    portfolio_page.cadastrar_aporte(
        ativo="CDB", quantidade="1000", preco="1.00", dias_inv=dias_inv, dias_plan=dias_plan
    )
    linha = portfolio_page.obter_linha_por_ativo_e_prazo("CDB", dias_inv, dias_plan)
    expect(linha).to_be_visible(timeout=10000)
    expect(portfolio_page.card_patrimonio_total).not_to_have_text(
        patrimonio_antes, timeout=10000
    )

    portfolio_page.excluir_linha(linha)

    expect(portfolio_page.card_patrimonio_total).to_have_text(
        patrimonio_antes, timeout=10000
    )
