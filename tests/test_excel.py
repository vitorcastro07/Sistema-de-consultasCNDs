from datetime import date, datetime

import pytest
from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.datavalidation import DataValidation

from services.excel_service import analisar
from utils.validacao import documento, nascimento


@pytest.mark.parametrize("entrada,tipo,valido", [
    ("529.982.247-25", "CPF", True),
    ("52998224724", "CPF", False),
    ("00.000.000/0001-91", "CNPJ", True),
    ("00000000000192", "CNPJ", False),
    ("11111111111", "CPF", False),
    ("12345", "indefinido", False),
])
def test_documento(entrada, tipo, valido):
    assert documento(entrada)[::2] == (tipo, valido)


def test_datas():
    for valor in (datetime(2000, 2, 29), "29/02/2000", "2000-02-29"):
        assert nascimento(valor) == "29/02/2000"
    for valor in (None, "29/02/2001", date.max):
        assert nascimento(valor) is None


def test_copia(tmp_path):
    origem, destino = tmp_path / "entrada.xlsx", tmp_path / "saida.xlsx"
    livro = Workbook()
    aba = livro.active
    aba.title = "Relatório"
    aba.append(["NOME", "CPF/CPNJ", "DATA DE NASCIMENTO", "MÊS 12 ", "PESQUISA DE CERTIDÃO NEGATIVA"])
    aba.append(["A", "52998224725", None, "OK", "Link"])
    aba["E2"].hyperlink = "https://example.org/"
    aba.append(["B", "52998224725", None, "EM ANDAMENTO", "=1+1"])
    aba.append(["C", "00000000000191", None, "PEND"])
    aba.append(["D", None, None, "Revisar"])
    aba["D3"].number_format = "@"
    aba["D10"].number_format = "@"
    menu = DataValidation(type="list", formula1='"OK,PEND,EM ANDAMENTO"')
    menu.add("D2:D10")
    aba.add_data_validation(menu)
    livro.save(origem)
    antes = origem.read_bytes()
    assert analisar(origem) == analisar(origem, destino)
    resumo = analisar(origem)
    assert resumo["registros"] == 4
    assert resumo["aptos sem duplicidade"] == resumo["documentos distintos repetidos"] == 1
    assert resumo["linhas com erro"] == 1
    for caminho in (destino, origem):
        with pytest.raises(FileExistsError):
            analisar(origem, caminho)
    assert origem.read_bytes() == antes
    nova = load_workbook(destino).active
    assert [nova[f"D{i}"].value for i in range(2, 6)] == ["OK", "PEND", "PEND", "Revisar"]
    assert nova["E2"].hyperlink.target == "https://example.org/"
    assert nova["E3"].value == "=1+1"
    assert nova["D3"].number_format == "@"
    assert nova.data_validations == aba.data_validations
    aba["B1"] = "OUTRO"
    livro.save(origem)
    with pytest.raises(ValueError, match="cabeçalhos"):
        analisar(origem)
