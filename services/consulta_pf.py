"""Inspeciona o formulário público de PF sem preencher nem enviar dados."""
import os

from playwright.sync_api import Error, Page, expect, sync_playwright

URL = "https://servicos.receitafederal.gov.br/servico/certidoes/#/home/cpf"


def verificar_campos(pagina: Page, timeout_ms: int = 15000) -> None:
    for nome in ("CPF", "Data de Nascimento"):
        campo = pagina.get_by_role("textbox", name=nome)
        try:
            expect(campo).to_be_visible(timeout=timeout_ms)
            expect(campo).to_be_editable(timeout=timeout_ms)
        except (AssertionError, Error) as erro:
            raise RuntimeError(f"Não foi possível confirmar o campo {nome}.") from erro


def main():
    with sync_playwright() as pw:
        navegador = pw.chromium.launch(
            headless=False, executable_path=os.getenv("CND_CHROMIUM")
        )
        try:
            pagina = navegador.new_page(accept_downloads=False)
            resposta = pagina.goto(URL, wait_until="domcontentloaded")
            if not resposta or not resposta.ok:
                raise RuntimeError("Falha ao abrir o portal da Receita.")
            verificar_campos(pagina)
            print("CPF e Data de Nascimento visíveis e editáveis. Nenhuma consulta enviada.")
        finally:
            navegador.close()


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as erro:
        raise SystemExit(str(erro)) from None
    except Error as erro:
        raise SystemExit(f"Falha do Playwright: {str(erro).splitlines()[0]}") from None
