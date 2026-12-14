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

Os testes verificam a estrutura do PDF, sem confirmar titularidade ou autenticidade.
O fluxo real ainda precisa de validação. Nenhum status muda nesta etapa.
Se o download falhar, verifique a situação no portal antes de repetir a emissão.
