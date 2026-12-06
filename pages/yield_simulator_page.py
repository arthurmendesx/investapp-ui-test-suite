from playwright.sync_api import Page

from pages.base_page import BasePage


class YieldSimulatorPage(BasePage):
    """Representa a tela do Simulador de Rentabilidade."""

    def __init__(self, page: Page):
        super().__init__(page)

        self.input_meses = page.locator("input[type='number']")

        self.botao_calcular = page.get_by_role(
            "button",
            name="Calcular Evolução"
        )

        self.grid_resultados = page.get_by_text(
            "Evolução Mês a Mês"
        )

        self.consolidado_resultados = page.get_by_text(
            "Consolidado e Rentabilidade Total"
        )

    def definir_meses(self, meses: str):
        self.input_meses.fill(meses)

    def calcular_evolucao(self):
        self.botao_calcular.click()

    def obter_grid_resultados(self):
        return self.grid_resultados

    def obter_consolidado(self):
        return self.consolidado_resultados

    def obter_limites_meses(self):
        return {
            "min": self.input_meses.get_attribute("min"),
            "max": self.input_meses.get_attribute("max")
        }

    def obter_mes_exibido(self, numero: int):
        return self.page.get_by_text(f"Mês {numero}", exact=True)

    def obter_total_carteira(self):
        return self.page.get_by_text("Total Carteira", exact=True)

    def obter_tipo_ativo(self, nome: str):
        return self.page.get_by_text(nome, exact=True).first
