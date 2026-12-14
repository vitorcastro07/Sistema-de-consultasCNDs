# Pessoa física — teste sem consulta

Com o ambiente virtual ativo, use `python -m pytest -q` para testar páginas
locais e downloads sintéticos. No Windows, instale o navegador com
`python -m playwright install chromium` se necessário.

O comando `python -m services.consulta_pf` abre o portal e verifica os campos
e o botão inicial sem enviar o formulário. A janela fecha após a verificação.

A função emitir_nova_pf é separada desse comando. Exige autorização individual
e o aviso de certidão válida visível. Aguarda o download durante o clique em
Emitir Nova Certidão. Configure DOWNLOAD_DIR no .env para uma pasta privada,
por exemplo DOWNLOAD_DIR="C:/Documentos/CND". O padrão é downloads no projeto.
O nome inclui o cliente e a data local do download. Repetições ganham um sufixo.

## Emissão individual experimental

O comando separado `python -m services.individual_pf` encerra por padrão sem
abrir o navegador. Valide esse comportamento antes de uma emissão autorizada.
Somente para uma operação real autorizada, configure DOWNLOAD_DIR em uma pasta
privada e DRY_RUN=false no .env. O operador precisa confirmar com EMITIR antes
de informar os dados no terminal local. Restaure DRY_RUN=true depois do teste.

O fluxo cobre apenas o aviso de certidão válida já existente. Confere o CPF
no aviso e busca no texto do PDF um CPF identificado pelo rótulo CPF.
PDFs digitalizados ou com outro formato podem ser recusados. Isso não verifica
autenticidade. Confira o arquivo manualmente. Nenhuma planilha é alterada.
Em caso de erro, confira o portal antes de repetir, pois a emissão pode ter ocorrido.
O fluxo completo foi testado apenas em páginas simuladas.
