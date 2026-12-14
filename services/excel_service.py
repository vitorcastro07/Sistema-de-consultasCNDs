"""Triagem offline da aba Relatório. Não acessa hyperlinks."""
import argparse
import re
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

from utils.validacao import documento, nascimento


def analisar(origem: Path, copia: Path | None = None):
    if any(p.suffix.lower() != ".xlsx" for p in (origem, copia) if p):
        raise ValueError("Use arquivos .xlsx")
    livro = load_workbook(origem)
    if "Relatório" not in livro.sheetnames:
        raise ValueError("Aba Relatório ausente")
    aba = livro["Relatório"]
    campos = [str(c.value).strip().upper() for c in aba[1][:5]]
    if (len(campos) != 5 or campos[0] not in ("NOME", "NOME / RAZÃO SOCIAL")
            or campos[1].replace(" ", "") not in ("CPF/CPNJ", "CPF/CNPJ")
            or campos[2] != "DATA DE NASCIMENTO"
            or not re.fullmatch(r"STATUS|MÊS\s*(?:0?[1-9]|1[012])", campos[3])
            or campos[4] not in ("PESQUISA DE CERTIDÃO NEGATIVA", "LINK DA CERTIDÃO")):
        raise ValueError("Confira os cabeçalhos A1:E1 antes de continuar")

    totais = Counter()
    documentos = Counter()
    candidatos = []
    for linha in aba.iter_rows(min_row=2, max_col=5):
        if not any(str(c.value or "").strip() or c.hyperlink for c in linha):
            continue
        _, doc, data, status, _ = linha
        estado = str(status.value or "").strip().upper()
        totais["registros"] += 1
        tipo, numero, valido = documento(doc.value)
        totais[tipo] += 1
        if numero:
            documentos[numero] += 1
        if estado not in ("OK", "PEND", "EM ANDAMENTO"):
            totais["status a revisar"] += 1
            continue
        totais[estado] += 1
        if estado == "OK":
            continue
        erro_data = tipo == "CPF" and not nascimento(data.value)
        if not valido:
            totais["documento inválido ou ausente"] += 1
        if erro_data:
            totais["data inválida ou ausente"] += 1
        if not valido or erro_data:
            totais["linhas com erro"] += 1
            if estado != "PEND":
                totais["alterações propostas para PEND"] += 1
                if copia:
                    status.value = "PEND"
        else:
            candidatos.append(numero)

    totais["documentos distintos repetidos"] = sum(n > 1 for n in documentos.values())
    totais["aptos sem duplicidade"] = sum(documentos[n] == 1 for n in candidatos)
    totais["aptos aguardando revisão de duplicidade"] = len(candidatos) - totais["aptos sem duplicidade"]
    if copia:
        with copia.open("xb") as arquivo:
            livro.save(arquivo)
    return totais


def main():
    parser = argparse.ArgumentParser(description="Triagem local sem consultas externas")
    parser.add_argument("origem", type=Path)
    parser.add_argument("--copia", type=Path, help="Novo XLSX com pendências de validação")
    args = parser.parse_args()
    try:
        resultado = analisar(args.origem, args.copia)
    except FileExistsError:
        parser.error("Destino já existente. Escolha outro nome.")
    except (ValueError, OSError) as erro:
        parser.error(str(erro))
    for chave, quantidade in resultado.items():
        print(f"{chave}: {quantidade}")


if __name__ == "__main__":
    main()
