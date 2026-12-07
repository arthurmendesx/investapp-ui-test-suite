"""
INTEGRANTE 8: caminhos negativos e acessibilidade básica
"""
from playwright.sync_api import Page, expect

from pages.accessibility_page import AccessibilityPage
from pages.navbar_component import NavbarComponent
from pages.portfolio_page import PortfolioPage


def test_formulario_vazio_nao_cadastra_aporte(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Submeter o formulário vazio é bloqueado e a tabela não muda."""
    navbar.navegar_para_carteira()
    total_antes = portfolio_page.total_de_ativos_listados()

    portfolio_page.submeter_formulario_vazio()

    assert portfolio_page.campo_quantidade_invalido()
    assert portfolio_page.total_de_ativos_listados() == total_antes


def test_aporte_negativo_nao_entra_na_carteira(
    logged_page: Page,
    navbar: NavbarComponent,
    portfolio_page: PortfolioPage,
):
    """Um aporte com quantidade negativa não deve ser incluído na tabela."""
    navbar.navegar_para_carteira()
    portfolio_page.aceitar_alertas_de_confirmacao()

    portfolio_page.cadastrar_aporte(
        ativo="CDB", quantidade="-50", preco="10.00", dias_inv="9", dias_plan="99"
    )

    linha = portfolio_page.obter_linha_por_ativo_e_prazo("CDB", "9", "99")
    try:
        expect(linha).to_have_count(0, timeout=5000)
    finally:
        if linha.count() > 0:
            portfolio_page.excluir_linha(linha)


def test_formulario_bloqueado_sem_login(
    page: Page,
    base_url: str,
    accessibility_page: AccessibilityPage,
):
    """Sem sessão, só a tela de boas-vindas aparece: carteira e formulário de aporte ficam bloqueados."""
    page.goto(base_url)

    expect(accessibility_page.secao_boas_vindas).to_be_visible(timeout=10000)
    expect(accessibility_page.link_carteira).to_have_count(0)
    expect(accessibility_page.botao_adicionar_aporte).to_have_count(0)


def test_acessibilidade_basica(
    page: Page,
    base_url: str,
    accessibility_page: AccessibilityPage,
):
    """Idioma declarado, imagens com alt, botões com nome e contraste do título."""
    page.goto(base_url)
    expect(accessibility_page.titulo_aplicacao).to_be_visible(timeout=10000)

    assert accessibility_page.idioma_do_documento() == "pt-BR"
    assert accessibility_page.obter_titulo().strip() != ""
    assert accessibility_page.imagens_sem_alt() == 0
    assert accessibility_page.botoes_sem_nome_acessivel() == 0
    assert accessibility_page.contraste_do_titulo() >= 3.0
