from playwright.sync_api import Page, Locator
from pages.base_page import BasePage


class PortfolioPage(BasePage):
    """Representa a aba da Carteira de Investimentos (Portfolio.jsx)."""

    def __init__(self, page: Page):
        super().__init__(page)
        # Formulário de Cadastro
        self.select_ativo = page.locator("[data-testid='select-asset-name']")
        self.input_quantidade = page.locator("[data-testid='input-asset-amount']")
        self.input_preco_compra = page.locator("[data-testid='input-asset-price']")
        self.input_dias_investidos = page.locator("[data-testid='input-asset-days-invested']")
        self.input_dias_planejados = page.locator("[data-testid='input-asset-planned-days']")
        self.botao_adicionar = page.locator("[data-testid='btn-add-asset']")
        # Indicadores e Tabela
        self.card_patrimonio_total = page.locator("[data-testid='summary-current-val']")
        self.linhas_tabela_carteira = page.locator("[data-testid='table-portfolio'] tbody tr")
        self.alerta_erro = page.locator("[data-testid='portfolio-error']")

    def cadastrar_aporte(self, ativo: str, quantidade: str, preco: str, dias_inv: str, dias_plan: str):
        """Preenche todos os campos do formulário e submete o novo aporte."""
        self.select_ativo.wait_for(state="visible")
        try:
            self.select_ativo.select_option(value=ativo)
        except Exception:
            self.select_ativo.select_option(label=f"{ativo}")
        self.input_quantidade.fill(quantidade)
        self.input_preco_compra.fill(preco)
        self.input_dias_investidos.fill(dias_inv)
        self.input_dias_planejados.fill(dias_plan)
        self.botao_adicionar.click()

    def obter_linha_por_ativo_e_prazo(self, nome_ativo: str, dias_inv: str, dias_plan: str) -> Locator:
        """
        Localiza especificamente a linha do ativo que corresponde aos dias cadastrados,
        evitando colisão com outros aportes do mesmo ativo.
        """
        texto_prazo = f"{dias_inv} / {dias_plan} dias"
        return self.linhas_tabela_carteira.filter(has_text=nome_ativo).filter(has_text=texto_prazo).first

    def obter_ultimo_ativo_cadastrado(self, nome_ativo: str) -> Locator:
        """Retorna a última linha inserida na tabela para o ativo informado."""
        return self.linhas_tabela_carteira.filter(has_text=nome_ativo).last

    def excluir_primeiro_ativo(self):
        """Clica no botão de exclusão da primeira linha da tabela."""
        botao_excluir = self.linhas_tabela_carteira.first.locator("[data-testid^='btn-delete-asset-']")
        botao_excluir.click()

    def total_de_ativos_listados(self) -> int:
        """Retorna o número atual de registros na tabela da carteira ignorando a mensagem de vazio."""
        self.page.wait_for_selector("[data-testid='table-portfolio'] tbody", timeout=5000)
        # Se contiver a mensagem de tabela vazia (colSpan="7"), o total é 0
        if self.linhas_tabela_carteira.filter(has_text="Nenhum ativo cadastrado").count() > 0:
            return 0
        return self.linhas_tabela_carteira.count()

    # ------------------------------------------------------------------
    # Integrante 4: exclusão de ativos e métricas consolidadas
    # ------------------------------------------------------------------
    def aceitar_alertas_de_confirmacao(self):
        """Aceita automaticamente qualquer alert/confirm aberto pela tela."""
        self.page.on("dialog", lambda dialogo: dialogo.accept())

    def aguardar_carteira_carregada(self):
        """Espera a tabela e o resumo da carteira terminarem de carregar da API."""
        self.linhas_tabela_carteira.first.wait_for(state="visible", timeout=10000)
        self.page.wait_for_load_state("networkidle")

    def obter_patrimonio_total(self) -> str:
        """Retorna o texto exibido no card de Patrimônio Atual."""
        self.card_patrimonio_total.wait_for(state="visible")
        return self.card_patrimonio_total.inner_text()

    def excluir_linha(self, linha: Locator):
        """Clica no botão de exclusão da linha informada."""
        linha.locator("[data-testid^='btn-delete-asset-']").click()

    def remover_aportes_residuais(self, nome_ativo: str, dias_inv: str, dias_plan: str):
        """Remove aportes iguais deixados por execuções anteriores interrompidas."""
        linha = self.obter_linha_por_ativo_e_prazo(nome_ativo, dias_inv, dias_plan)
        for _ in range(10):
            if linha.count() == 0:
                break
            self.excluir_linha(linha)
            self.page.wait_for_timeout(1500)

    # ------------------------------------------------------------------
    # Integrante 8: validações de formulário
    # ------------------------------------------------------------------
    def submeter_formulario_vazio(self):
        self.select_ativo.wait_for(state="visible")
        self.input_quantidade.fill("")
        self.input_preco_compra.fill("")
        self.input_dias_investidos.fill("")
        self.input_dias_planejados.fill("")
        self.botao_adicionar.click()

    def campo_quantidade_invalido(self) -> bool:
        """True quando a validação nativa do navegador bloqueia o campo."""
        return self.input_quantidade.evaluate("e => !e.checkValidity()")
