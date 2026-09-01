# Conversor de Arquivos

Aplicação em Python com Streamlit para converter dados entre formatos usados em
manipulação de arquivos: dict Python, CSV, JSON e XLSX.

## Autores

- Gabriel Leser Donato
- Jorge Meert
- Vinicius Henrique

## Funcionalidades

- Converter um dict Python para JSON.
- Converter um dict Python para CSV.
- Converter arquivos JSON para CSV.
- Converter arquivos CSV para JSON.
- Converter arquivos XLSX para CSV.
- Converter arquivos CSV para XLSX.
- Exibir uma pré-visualização dos dados antes do download.
- Tratar erros de entrada, leitura e conversão com mensagens para o usuário.

## Lógica computacional

O projeto usa o pandas como estrutura central de manipulação de dados. Todas as
entradas são transformadas em um DataFrame, o que permite reutilizar a mesma
lógica de pré-visualização e exportação para diferentes formatos.

O fluxo principal é:

1. Identificar se a entrada veio de um arquivo ou de um dict Python digitado.
2. Validar o formato informado.
3. Ler a entrada e transformar os dados em um DataFrame.
4. Exibir métricas de linhas, colunas e origem dos dados.
5. Permitir que o usuário escolha o formato de saída compatível.
6. Gerar o arquivo convertido em memória.
7. Disponibilizar o download do resultado.

Para dict Python, o app usa `ast.literal_eval`, que interpreta estruturas
literais de forma mais segura do que `eval`. Para JSON, a leitura é feita com
`json.loads`. Para CSV e XLSX, são usadas as funções `read_csv`, `read_excel`,
`to_csv` e `to_excel` do pandas.

## Tratamento de erros

A aplicação usa validações antes da conversão e blocos `try/except` para lidar
com falhas de entrada, leitura e geração de arquivos. Em vez de encerrar com um
erro técnico na tela, o app mostra uma mensagem amigável com `st.error`,
`st.warning`, `st.info` ou `st.caption`.

Os tratamentos implementados são:

- Nenhum arquivo enviado: a aba **Arquivos** exibe uma mensagem informativa e
aguarda o upload antes de tentar qualquer conversão.
- Extensão inválida: o app verifica a extensão do arquivo com `obter_extensao`.
Se não for `csv`, `json` ou `xlsx`, a execução é interrompida com uma mensagem
orientando o usuário a enviar um formato aceito.
- JSON mal formatado: ao ler arquivos `.json`, o código captura
`json.JSONDecodeError` e informa que o JSON precisa estar bem formatado.
- Codificação incompatível: se o arquivo de texto não puder ser decodificado em
UTF-8, o app captura `UnicodeDecodeError` e orienta o usuário a usar arquivos
com essa codificação.
- Arquivo Excel sem dependência instalada: ao ler ou gerar `.xlsx`, o pandas
precisa do `openpyxl`. Se a dependência não estiver instalada, o app captura
`ImportError` e informa que as dependências devem ser verificadas.
- Dict Python vazio: antes de interpretar o texto digitado, o app verifica se
existe conteúdo e mostra uma mensagem caso o campo esteja vazio.
- Dict Python com sintaxe inválida: a leitura é feita com `ast.literal_eval`.
Quando a estrutura digitada não é um literal Python válido, o app captura
`SyntaxError` ou `ValueError` e informa que não conseguiu interpretar o dict.
- Entrada que não é dict nem lista: se o texto digitado ou o JSON carregado não
representar um `dict` ou uma lista de registros, o app gera uma mensagem de
formato inválido.
- Dados sem linhas: depois de transformar a entrada em DataFrame, o app verifica
`df.empty`. Se não houver dados para converter, exibe um aviso e interrompe o
download.
- Pré-visualização com apenas uma linha: quando há somente uma linha, o app não
exibe o `slider`, evitando o erro do Streamlit em que `min_value` e `max_value`
seriam iguais.
- Falhas inesperadas na leitura: qualquer outro erro durante a leitura do arquivo
é capturado com `Exception`, exibindo uma mensagem geral e o detalhe técnico em
`st.caption`.
- Falhas inesperadas na conversão: erros não previstos ao gerar CSV, JSON ou
XLSX também são capturados, evitando quebra da interface e exibindo o motivo ao
usuário.

Além disso, a aba **Dict Python** usa `st.session_state` para manter o resultado
processado após o clique em **Processar dict**. Isso evita que a tela volte ao
passo anterior quando o usuário altera o formato de saída no seletor.

## Como executar

1. Instale as dependências:

```bash
pip install -r requirements.txt
```

2. Inicie a aplicação:

```bash
streamlit run app.py
```

3. Use a aba **Arquivos** para enviar CSV, JSON ou XLSX, conferir a
pré-visualização, escolher o formato de saída e baixar o arquivo convertido.

4. Use a aba **Dict Python** para digitar um dict Python e exportar o resultado
em JSON ou CSV.

## Exemplo de dict Python

```python
{'nome': 'Ana', 'idade': 20, 'curso': 'Python'}
```

Também é possível informar uma lista de dicts:

```python
[
    {'nome': 'Ana', 'idade': 20},
    {'nome': 'Bruno', 'idade': 22}
]
```
