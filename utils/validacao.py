import re
from datetime import date, datetime


def documento(valor):
    """Retorna tipo, dígitos e validade sem inferir zeros perdidos."""
    texto = re.sub(r"[./\s-]", "", str(valor or ""))
    tipo = {11: "CPF", 14: "CNPJ"}.get(len(texto))
    if not tipo or not re.fullmatch("[0-9]+", texto):
        return "indefinido", "", False
    pesos = ([10, 9, 8, 7, 6, 5, 4, 3, 2] if tipo == "CPF"
             else [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])
    base = list(map(int, texto[:-2]))
    for serie in (pesos, [pesos[0] + 1] + pesos):
        resto = sum(a * b for a, b in zip(base, serie, strict=True)) % 11
        base.append(0 if resto < 2 else 11 - resto)
    return tipo, texto, len(set(texto)) > 1 and base[-2:] == list(map(int, texto[-2:]))


def nascimento(valor):
    if isinstance(valor, datetime):
        valor = valor.date()
    if isinstance(valor, str):
        for formato in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                valor = datetime.strptime(valor.strip(), formato).date()
                break
            except ValueError:
                continue
    if isinstance(valor, date) and valor <= date.today():
        return valor.strftime("%d/%m/%Y")
    return None
