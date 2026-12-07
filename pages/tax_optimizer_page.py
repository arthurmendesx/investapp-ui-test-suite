from playwright.sync_api import Page, Locator

from pages.base_page import BasePage


class TaxOptimizerPage(BasePage):
    """Representa a aba do Otimizador Fiscal de Resgate (TaxSimulator.jsx)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.secao = page.locator("[data-testid='section-tax-simulator']")
        self.input_valor_resgate = page.locator("[data-testid='input-withdraw-amount']")
        self.botao_simular = page.locator("[data-testid='btn-calc-withdrawal']")
        self.tabela_resultado = page.locator("[data-testid='table-tax-optimization']")
        self.linhas_resultado = page.locator("[data-testid='table-tax-optimization'] tbody tr")
        self.badge_melhor_opcao = page.locator(".badge-best-option")
        self.badges_outras_opcoes = page.locator(".badge-option")

    def informar_valor_resgate(self, valor: str):
        self.input_valor_resgate.wait_for(state="visible")
        self.input_valor_resgate.fill(valor)

    def simular(self):
        self.botao_simular.click()

    def simular_resgate(self, valor: str):
        """Digita o valor desejado e submete a análise fiscal."""
        self.informar_valor_resgate(valor)
        self.simular()

    def primeira_linha(self) -> Locator:
        return self.linhas_resultado.first

    def valor_resgate_invalido(self) -> bool:
        """True quando o navegador bloqueia o envio (campo obrigatório vazio)."""
        return self.input_valor_resgate.evaluate("e => !e.checkValidity()")
