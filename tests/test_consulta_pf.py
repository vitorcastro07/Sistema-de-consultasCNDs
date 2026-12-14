import os

import pytest
from playwright.sync_api import sync_playwright

from services.consulta_pf import verificar_campos, verificar_emissao


@pytest.fixture(scope="module")
def navegador():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CND_CHROMIUM"))
        yield browser
        browser.close()


@pytest.mark.parametrize("data", ["", "disabled", "readonly", "hidden", None])
def test_formulario_local(navegador, data):
    pagina = navegador.new_page()
    try:
        html = '<label>CPF<input></label>'
        if data is not None:
            html += f'<label>Data de Nascimento<input {data}></label>'
        pagina.set_content(html)
        if data == "":
            verificar_campos(pagina)
            assert pagina.locator("input").evaluate_all(
                "inputs => inputs.every(i => !i.value && i !== document.activeElement)"
            )
        else:
            with pytest.raises(RuntimeError, match="Data de Nascimento"):
                verificar_campos(pagina, timeout_ms=300)
    finally:
        pagina.close()


@pytest.mark.parametrize("nome", ["Emitir Certidão", "Consultar Certidão", "Emitir Certidão antiga"])
def test_identifica_emissao_sem_clicar(navegador, nome):
    pagina = navegador.new_page()
    try:
        pagina.set_content(f'<button onclick="document.title=1">{nome}</button>')
        if nome == "Emitir Certidão":
            verificar_emissao(pagina)
        else:
            with pytest.raises(RuntimeError, match="Emitir Certidão"):
                verificar_emissao(pagina, timeout_ms=300)
        assert pagina.title() == ""
    finally:
        pagina.close()
