# Triagem local de Excel

Na raiz do projeto, com as dependências instaladas, coloque uma cópia de teste
em CND_TESTE.xlsx e execute no PowerShell

```powershell
python -m pytest -q
python -m services.excel_service .\CND_TESTE.xlsx
python -m services.excel_service .\CND_TESTE.xlsx --copia .\revisao.xlsx
```

O segundo comando mostra somente contagens. O terceiro também cria um arquivo
novo e recusa sobrescritas. Os totais são anteriores às alterações. Guarde
a saída em local privado, pois ela contém os mesmos dados pessoais da entrada.

A aba Relatório deve ter nome, documento, nascimento, status mensal e link
em A1:E1. O leitor aceita CPF/CPNJ e CPF/CNPJ. Use documentos numéricos
armazenados como texto para preservar zeros. CNPJ alfanumérico fica fora
desta versão. Datas podem ser nativas do Excel, DD/MM/AAAA ou AAAA-MM-DD.
A validação matemática não comprova identidade ou regularidade fiscal.

Somente PEND e EM ANDAMENTO passam pela triagem. A cópia marca PEND se o
documento falhar ou faltar nascimento válido para CPF. Duplicidades são
contadas na aba inteira e separadas para revisão. OK e status desconhecidos
ficam intactos. Confira no Excel o menu de D, os links de E e os registros OK.
Use o modelo testado. Recursos avançados do Excel podem mudar ao salvar com
OpenPyXL. Nenhuma fórmula é calculada e nenhum link é acessado pelo módulo.
