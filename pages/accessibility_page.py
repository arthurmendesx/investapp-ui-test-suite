from playwright.sync_api import Page

from pages.base_page import BasePage


class AccessibilityPage(BasePage):
    """Verificações básicas de acessibilidade da SPA (Integrante 8)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.secao_boas_vindas = page.locator("[data-testid='welcome-hero']")
        self.link_carteira = page.locator("[data-testid='nav-portfolio']")
        self.botao_adicionar_aporte = page.locator("[data-testid='btn-add-asset']")
        self.titulo_aplicacao = page.locator("[data-testid='app-title']")

    def idioma_do_documento(self) -> str:
        return self.page.evaluate("() => document.documentElement.lang")

    def imagens_sem_alt(self) -> int:
        return self.page.locator("img:not([alt])").count()

    def botoes_sem_nome_acessivel(self) -> int:
        return self.page.evaluate(
            """() => [...document.querySelectorAll('button')].filter(b =>
                !(b.innerText || '').trim() && !b.getAttribute('aria-label')
                && !b.getAttribute('title')).length"""
        )

    def contraste_do_titulo(self) -> float:
        """Razão de contraste (WCAG) entre a cor do título e o fundo efetivo."""
        return self.titulo_aplicacao.evaluate(
            """el => {
                const rgb = c => (c.match(/[\\d.]+/g) || []).map(Number);
                const lum = ([r, g, b]) => {
                    const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
                    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
                };
                const fg = rgb(getComputedStyle(el).color);
                let node = el, bg = null;
                while (node) {
                    const c = rgb(getComputedStyle(node).backgroundColor);
                    if (c.length >= 3 && (c.length < 4 || c[3] > 0)) { bg = c; break; }
                    node = node.parentElement;
                }
                bg = bg || [255, 255, 255];
                const [a, b] = [lum(fg), lum(bg)].sort((x, y) => y - x);
                return (a + 0.05) / (b + 0.05);
            }"""
        )
