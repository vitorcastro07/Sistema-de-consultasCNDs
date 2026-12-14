"""Recepção local de PDFs. A identificação fiscal exige validação separada."""
import re
from datetime import date
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory

from dotenv import dotenv_values
from playwright.sync_api import Page
from pypdf import PdfReader

from config import ROOT


def _salvar_nova_pf(pagina: Page, nome: str, *, raiz: Path = ROOT,
                    cpf_esperado: str, timeout_ms: int = 30000) -> Path:
    """Chamar apenas após confirmação do aviso e autorização de emissão."""
    pasta = raiz / (dotenv_values(raiz / ".env").get("DOWNLOAD_DIR") or "downloads")
    pasta.mkdir(parents=True, exist_ok=True)
    cliente = re.sub(r"[^A-Za-zÀ-ÖØ-öø-ÿ]+", "_", nome).strip("_")[:80] or "CLIENTE"
    base = f"CND_PF_{cliente}_{date.today().isoformat()}"
    with TemporaryDirectory(dir=pasta) as temp:
        parcial = Path(temp) / "arquivo.part"
        with pagina.expect_download(timeout=timeout_ms) as evento:
            pagina.get_by_text("Emitir Nova Certidão", exact=True).click(timeout=timeout_ms)
        evento.value.save_as(parcial)
        with parcial.open("rb") as dados:
            pdf = PdfReader(dados, strict=True)
            if pdf.is_encrypted or not len(pdf.pages):
                raise ValueError("PDF protegido ou sem páginas.")
            texto = "\n".join(pagina_pdf.extract_text() for pagina_pdf in pdf.pages)
            titulares = re.findall(
                r"\bCPF\s*:?\s*(\d{3}\.?\d{3}\.?\d{3}-?\d{2})(?!\d)", texto, re.I
            )
            if {re.sub(r"\D", "", cpf) for cpf in titulares} != {cpf_esperado}:
                raise ValueError("CPF ausente, ambíguo ou divergente no PDF.")
            dados.seek(0)
            for indice in range(1000):
                sufixo = f"_{indice}" if indice else ""
                destino = pasta / f"{base}{sufixo}.pdf"
                try:
                    arquivo = destino.open("xb")
                except FileExistsError:
                    continue
                try:
                    with arquivo:
                        copyfileobj(dados, arquivo)
                except OSError:
                    destino.unlink(missing_ok=True)
                    raise
                return destino
    raise FileExistsError("Limite de nomes repetidos atingido.")
