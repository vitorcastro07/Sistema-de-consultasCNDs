# CND Automator — inicialização local

Extraia os arquivos na raiz do projeto, ao lado de README.md. Preserve sua .venv.
No PowerShell, com Python 3.12 instalado e a pasta do projeto aberta, execute

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m pytest -q
git status --short
```

Espere a mensagem de início local e três testes aprovados. Cada início registra
um evento em database/cnd_automator.db e em logs/cnd.log. Os testes usam pastas temporárias.
O Git deve mostrar apenas código, documentação e configuração de exemplo.
Confira os nomes antes de adicionar arquivos. O .gitignore não protege arquivos já rastreados.

## Organização

- main.py cria as pastas locais, configura o log rotativo e inicia o banco.
- config.py lê DATABASE_PATH do .env opcional. Caminhos relativos partem da raiz.
  Se necessário, copie .env.example para .env sem sobrescrever configurações existentes.
  Os demais parâmetros são reservados para etapas futuras.
- database/database.py cria a tabela execucoes e registra cada inicialização em UTC.
- tests/test_inicio.py verifica persistência, configuração e registro de falha.
- requirements.txt lista as dependências do projeto. Os arquivos __init__.py
  identificam pacotes Python. app, services, models e utils ficam reservados
  para interface, integrações, modelos de dados e utilitários.
- credentials, backups e downloads ficam locais. Mantenha essas pastas privadas.

Esta etapa termina após inicializar o banco. Ainda não abre uma interface,
lê planilhas, consulta portais ou envia arquivos.
