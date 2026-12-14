"""Emissão de uma única PF, com confirmação interativa."""
import os
import re
from getpass import getpass

from dotenv import dotenv_values
from playwright.sync_api import Error, sync_playwright
from pypdf.errors import PdfReadError

from config import ROOT
from services.consulta_pf import URL, emitir_nova_pf, verificar_campos, verificar_emissao
from utils.validacao import documento, nascimento


def executar(pagina, nome, cpf, data, *, autorizado=False, raiz=ROOT, timeout=30000):
    if not autorizado or dotenv_values(raiz / ".env").get("DRY_RUN") != "false":
        raise PermissionError("Emissão desativada.")
    tipo, numero, valido = documento(cpf)
    dia = nascimento(data)
    if not valido or tipo != "CPF" or not dia or not nome.strip():
        raise ValueError("Confira nome, CPF e data de nascimento.")
    verificar_campos(pagina, timeout)
    verificar_emissao(pagina, timeout)
    if pagina.url != URL:
        raise RuntimeError("Endereço inesperado. Operação interrompida.")
    campo = pagina.get_by_role("textbox", name="CPF")
    calendario = pagina.get_by_role("textbox", name="Data de Nascimento")
    campo.fill(f"{numero[:3]}.{numero[3:6]}.{numero[6:9]}-{numero[9:]}")
    calendario.fill(dia)
    calendario.blur()
    if documento(campo.input_value())[1] != numero or nascimento(calendario.input_value()) != dia:
        raise RuntimeError("O formulário não manteve os valores informados.")
    pagina.get_by_role("button", name="Emitir Certidão", exact=True).click(timeout=timeout)
    pagina.get_by_text("Certidão Válida Encontrada", exact=True).wait_for(timeout=timeout)
    aviso = pagina.get_by_text("Já existe uma certidão válida para o CPF", exact=False)
    texto = aviso.inner_text(timeout=timeout)
    numeros = re.findall(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)", texto)
    if pagina.url != URL or len(numeros) != 1 or documento(numeros[0])[1] != numero:
        raise RuntimeError("Não foi possível confirmar o CPF no aviso.")
    return emitir_nova_pf(pagina, nome, cpf_esperado=numero, autorizado=True, raiz=raiz)


def main():
    if dotenv_values(ROOT / ".env").get("DRY_RUN") != "false":
        raise SystemExit("Modo de simulação ativo. Nenhum dado enviado.")
    if input("Digite EMITIR para autorizar uma emissão real de PF: ") != "EMITIR":
        return
    nome = input("Nome para o arquivo: ")
    cpf = getpass("CPF (oculto): ")
    data = getpass("Nascimento DD/MM/AAAA (oculto): ")
    with sync_playwright() as pw:
        navegador = pw.chromium.launch(headless=False, executable_path=os.getenv("CND_CHROMIUM"))
        try:
            pagina = navegador.new_page(accept_downloads=True)
            resposta = pagina.goto(URL, wait_until="domcontentloaded")
            if not resposta or not resposta.ok:
                raise RuntimeError("Portal indisponível.")
            executar(pagina, nome, cpf, data, autorizado=True)
            print("PDF salvo. Confira o titular no arquivo. Planilha inalterada.")
        finally:
            navegador.close()


if __name__ == "__main__":
    try:
        main()
    except (Error, OSError, ValueError, RuntimeError, PdfReadError) as erro:
        raise SystemExit(f"Operação interrompida ({type(erro).__name__}). Confira o portal antes de repetir.") from None
