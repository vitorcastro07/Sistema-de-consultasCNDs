"""Inspeciona o formulário público de PF sem preencher nem enviar dados."""
import os
from pathlib import Path

from config import ROOT
from services.download_pdf import _salvar_nova_pf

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


def verificar_emissao(pagina: Page, timeout_ms: int = 15000) -> None:
    botao = pagina.get_by_role("button", name="Emitir Certidão", exact=True)
    try:
        expect(botao).to_be_visible(timeout=timeout_ms)
    except (AssertionError, Error) as erro:
        raise RuntimeError("Não foi possível identificar o botão Emitir Certidão.") from erro


def aviso_certidao_valida(pagina: Page) -> bool:
    """Verifica a tela atual. Ausência do aviso não determina a situação fiscal."""
    textos = ("Certidão Válida Encontrada", "Consultar Certidão", "Emitir Nova Certidão")
    return all(
        pagina.get_by_text(texto, exact=True).filter(visible=True).count() > 0
        for texto in textos
    )


def emitir_nova_pf(pagina: Page, nome: str, *, cpf_esperado: str, autorizado: bool = False,
                     raiz: Path = ROOT) -> Path:
    """Etapa individual, com a janela de confirmação já aberta."""
    if not autorizado:
        raise PermissionError("Emissão individual não autorizada.")
    if not aviso_certidao_valida(pagina):
        raise RuntimeError("Aviso de certidão válida não confirmado.")
    return _salvar_nova_pf(pagina, nome, cpf_esperado=cpf_esperado, raiz=raiz)


def main():
    with sync_playwright() as pw:
        navegador = pw.chromium.launch(
            headless=False, executable_path=os.getenv("CND_CHROMIUM")
        )
        try:
            pagina = navegador.new_page(accept_downloads=True)
            resposta = pagina.goto(URL, wait_until="domcontentloaded")
            if not resposta or not resposta.ok:
                raise RuntimeError("Falha ao abrir o portal da Receita.")
            verificar_campos(pagina)
            verificar_emissao(pagina)
            print("Campos de PF e botão Emitir Certidão identificados. Nenhuma consulta enviada.")
        finally:
            navegador.close()


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as erro:
        raise SystemExit(str(erro)) from None
    except Error as erro:
        raise SystemExit(f"Falha do Playwright: {str(erro).splitlines()[0]}") from None
