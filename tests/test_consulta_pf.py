import os

import pytest
from playwright.sync_api import sync_playwright

from services.consulta_pf import aviso_certidao_valida, verificar_campos, verificar_emissao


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


@pytest.mark.parametrize("oculto,acao,esperado", [
    ("", "Emitir Nova Certidão", True),
    ("hidden", "Emitir Nova Certidão", False),
    ("", "Emitir Certidão", False),
])
def test_aviso_existente(navegador, oculto, acao, esperado):
    pagina = navegador.new_page()
    try:
        pagina.set_content(f"""
            <button>Consultar Certidão</button>
            <section {oculto}>
                <h2>Certidão Válida Encontrada</h2>
                <button>Consultar Certidão</button>
                <button>{acao}</button>
            </section>
            <script>document.onclick = () => document.title = 'clicou'</script>
        """)
        assert aviso_certidao_valida(pagina) is esperado
        assert pagina.title() == ""
    finally:
        pagina.close()


@pytest.mark.parametrize("valido", [True, False])
def test_download_local(navegador, tmp_path, valido):
    from base64 import b64encode
    from pypdf.errors import PdfReadError
    from services.consulta_pf import emitir_nova_pf

    pagina = navegador.new_page(accept_downloads=True)
    try:
        (tmp_path / ".env").write_text("DOWNLOAD_DIR=pasta de teste")
        pagina.set_content("<p>CPF: 529.982.247-25</p>")
        conteudo = pagina.pdf() if valido else b"erro"
        url = "data:application/pdf;base64," + b64encode(conteudo).decode()
        pagina.set_content(f"""
            <h2>Certidão Válida Encontrada</h2>
            <button>Consultar Certidão</button>
            <a download="ignorado.pdf" href="{url}">Emitir Nova Certidão</a>
        """)
        with pytest.raises(PermissionError):
            emitir_nova_pf(pagina, "Teste", cpf_esperado="52998224725", raiz=tmp_path)
        if not valido:
            with pytest.raises(PdfReadError):
                emitir_nova_pf(pagina, "Teste", cpf_esperado="52998224725", autorizado=True, raiz=tmp_path)
            assert not list(tmp_path.rglob("*.pdf"))
            return
        with pytest.raises(ValueError, match="CPF ausente"):
            emitir_nova_pf(pagina, "Teste", cpf_esperado="00000000000", autorizado=True, raiz=tmp_path)
        assert not list(tmp_path.rglob("*.pdf"))
        arquivos = [emitir_nova_pf(pagina, "Teste/A", cpf_esperado="52998224725", autorizado=True, raiz=tmp_path)
                    for _ in range(2)]
        assert arquivos[0] != arquivos[1]
        for caminho in arquivos:
            assert caminho.parent == tmp_path / "pasta de teste"
            assert caminho.name.startswith("CND_PF_Teste_A_")
            assert caminho.read_bytes() == conteudo
    finally:
        pagina.close()


@pytest.mark.parametrize("mesmo", [True, False])
def test_individual_simulada(navegador, tmp_path, mesmo):
    from base64 import b64encode
    from services.individual_pf import URL, executar

    pagina = navegador.new_page()
    try:
        pagina.set_content("<p>CPF: 529.982.247-25</p>")
        pdf = pagina.pdf()
        link = "data:application/pdf;base64," + b64encode(pdf).decode()
        cpf = "52998224725"
        aviso = cpf if mesmo else "00000000000"
        html = f"""
        <label>CPF<input></label><label>Data de Nascimento<input></label>
        <button onclick="document.querySelector('section').hidden=false">Emitir Certidão</button>
        <section hidden><h2>Certidão Válida Encontrada</h2>
        <p>Já existe uma certidão válida para o CPF {aviso}.</p>
        <button>Consultar Certidão</button>
        <a download="teste.pdf" href="{link}">Emitir Nova Certidão</a></section>"""
        pagina.route("**/*", lambda rota: rota.fulfill(body=html, content_type="text/html; charset=utf-8"))
        pagina.goto(URL)
        args = (pagina, "Teste", cpf, "01/01/2000")
        with pytest.raises(PermissionError):
            executar(*args, autorizado=True, raiz=tmp_path)
        (tmp_path / ".env").write_text("DRY_RUN=false")
        with pytest.raises(PermissionError):
            executar(*args, raiz=tmp_path)
        assert pagina.get_by_role("textbox", name="CPF").input_value() == ""
        if mesmo:
            assert executar(*args, autorizado=True, raiz=tmp_path).read_bytes() == pdf
        else:
            with pytest.raises(RuntimeError, match="CPF no aviso"):
                executar(*args, autorizado=True, raiz=tmp_path)
            assert not list(tmp_path.rglob("*.pdf"))
    finally:
        pagina.close()
