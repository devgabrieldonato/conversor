import ast
import io
import json

import pandas as pd
import streamlit as st


FORMATOS_SUPORTADOS = {
    "csv": "CSV",
    "json": "JSON",
    "xlsx": "Excel (XLSX)",
}

MIME_TYPES = {
    "csv": "text/csv",
    "json": "application/json",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def obter_extensao(nome_arquivo):
    if not nome_arquivo or "." not in nome_arquivo:
        return ""
    return nome_arquivo.rsplit(".", 1)[-1].lower()


def ler_arquivo(arquivo, formato):
    if formato == "csv":
        return pd.read_csv(arquivo)

    if formato == "json":
        conteudo = arquivo.getvalue().decode("utf-8")
        dados_json = json.loads(conteudo)
        return dados_para_dataframe(dados_json)

    if formato == "xlsx":
        return pd.read_excel(arquivo)

    raise ValueError("Formato de arquivo não suportado.")


def dados_para_dataframe(dados):
    if isinstance(dados, list):
        if not dados:
            return pd.DataFrame()
        return pd.json_normalize(dados)

    if isinstance(dados, dict):
        if not dados:
            return pd.DataFrame()
        if all(not isinstance(valor, (list, tuple, dict)) for valor in dados.values()):
            return pd.DataFrame([dados])
        try:
            return pd.DataFrame(dados)
        except ValueError:
            return pd.json_normalize(dados)

    raise ValueError("Os dados precisam estar em formato de dict ou lista de dicts.")


def ler_dict_python(texto):
    if not texto.strip():
        raise ValueError("Informe um dict Python para converter.")

    dados = ast.literal_eval(texto)
    if not isinstance(dados, (dict, list)):
        raise ValueError("A entrada precisa ser um dict Python ou uma lista de dicts.")

    return dados_para_dataframe(dados)


def converter_dataframe(df, formato_saida, dados_json=None):
    buffer = io.BytesIO()

    if formato_saida == "csv":
        conteudo = df.to_csv(index=False).encode("utf-8")
        return conteudo, MIME_TYPES["csv"], "csv"

    if formato_saida == "json":
        dados = dados_json if dados_json is not None else df.to_dict(orient="records")
        conteudo_json = json.dumps(dados, ensure_ascii=False, indent=2)
        return conteudo_json.encode("utf-8"), MIME_TYPES["json"], "json"

    if formato_saida == "xlsx":
        df.to_excel(buffer, index=False)
        buffer.seek(0)
        return buffer.getvalue(), MIME_TYPES["xlsx"], "xlsx"

    raise ValueError("Formato de saída não suportado.")


def nome_download(nome_original, extensao_saida):
    nome_base = "arquivo_convertido"
    if nome_original and "." in nome_original:
        nome_base = nome_original.rsplit(".", 1)[0]
    elif nome_original:
        nome_base = nome_original
    return f"{nome_base}_convertido.{extensao_saida}"


def exibir_pre_visualizacao(df, formato_origem, chave):
    if df.empty:
        st.warning("Os dados foram carregados, mas não contêm linhas para conversão.")
        st.stop()

    st.success(f"Dados carregados como {formato_origem}.")

    colunas_metricas = st.columns(3)
    colunas_metricas[0].metric("Linhas", f"{len(df):,}".replace(",", "."))
    colunas_metricas[1].metric("Colunas", f"{len(df.columns):,}".replace(",", "."))
    colunas_metricas[2].metric("Origem", formato_origem)

    st.subheader("Pré-visualização dos dados")
    maximo_pre_visualizacao = min(100, len(df))
    if maximo_pre_visualizacao == 1:
        quantidade_linhas = 1
    else:
        quantidade_linhas = st.slider(
            "Quantidade de linhas na pré-visualização",
            min_value=1,
            max_value=maximo_pre_visualizacao,
            value=min(10, maximo_pre_visualizacao),
            key=f"{chave}_linhas_preview",
        )
    st.dataframe(df.head(quantidade_linhas), use_container_width=True)


def selecionar_formato_saida(opcoes_disponiveis, chave):
    labels_disponiveis = [FORMATOS_SUPORTADOS[formato] for formato in opcoes_disponiveis]
    formato_saida_label = st.selectbox(
        "Escolha o formato de saída",
        options=labels_disponiveis,
        index=0,
        key=f"{chave}_formato_saida",
    )
    return {
        nome_legivel: extensao_arquivo
        for extensao_arquivo, nome_legivel in FORMATOS_SUPORTADOS.items()
    }[formato_saida_label]


def exibir_download(df, nome_base, opcoes_saida, chave, dados_json=None):
    st.subheader("Configurações da conversão")
    formato_saida = selecionar_formato_saida(opcoes_saida, chave)

    try:
        conteudo_convertido, mime_type, extensao_download = converter_dataframe(
            df,
            formato_saida,
            dados_json=dados_json,
        )
    except ImportError as erro:
        st.error(
            "Não foi possível gerar o arquivo Excel. "
            "Verifique se as dependências estão instaladas corretamente."
        )
        st.caption(str(erro))
        st.stop()
    except Exception as erro:
        st.error("Não foi possível converter os dados.")
        st.caption(str(erro))
        st.stop()

    st.download_button(
        label="Baixar arquivo convertido",
        data=conteudo_convertido,
        file_name=nome_download(nome_base, extensao_download),
        mime=mime_type,
        key=f"{chave}_download",
    )


def processar_upload():
    arquivo_enviado = st.file_uploader(
        "Envie um arquivo",
        type=list(FORMATOS_SUPORTADOS.keys()),
        help="Formatos aceitos: CSV, JSON e XLSX.",
    )

    if not arquivo_enviado:
        st.info("Envie um arquivo para iniciar a conversão.")
        return

    extensao = obter_extensao(arquivo_enviado.name)

    if extensao not in FORMATOS_SUPORTADOS:
        st.error("Formato inválido. Envie um arquivo CSV, JSON ou XLSX.")
        st.stop()

    try:
        df = ler_arquivo(arquivo_enviado, extensao)
    except json.JSONDecodeError:
        st.error("Não foi possível ler o JSON. Verifique se o arquivo está bem formatado.")
        st.stop()
    except UnicodeDecodeError:
        st.error("Não foi possível decodificar o arquivo. Use arquivos em UTF-8.")
        st.stop()
    except ImportError as erro:
        st.error(
            "Não foi possível processar arquivos Excel. "
            "Verifique se as dependências estão instaladas corretamente."
        )
        st.caption(str(erro))
        st.stop()
    except Exception as erro:
        st.error("Não foi possível ler o arquivo enviado.")
        st.caption(str(erro))
        st.stop()

    exibir_pre_visualizacao(df, FORMATOS_SUPORTADOS[extensao], "arquivo")

    if extensao == "json":
        opcoes_saida = ["csv"]
    elif extensao == "csv":
        opcoes_saida = ["json", "xlsx"]
    else:
        opcoes_saida = ["csv"]

    exibir_download(df, arquivo_enviado.name, opcoes_saida, "arquivo")


def processar_dict_python():
    exemplo = "{'nome': 'Ana', 'idade': 20, 'curso': 'Python'}"
    texto_dict = st.text_area(
        "Digite ou cole um dict Python",
        value=exemplo,
        height=160,
        key="dict_texto",
    )

    if st.button("Processar dict"):
        try:
            dados = ast.literal_eval(texto_dict)
            if not isinstance(dados, (dict, list)):
                raise ValueError("A entrada precisa ser um dict Python ou uma lista de dicts.")
            df = dados_para_dataframe(dados)
        except (SyntaxError, ValueError) as erro:
            st.error("Não foi possível interpretar o dict Python informado.")
            st.caption(str(erro))
            st.stop()
        except Exception as erro:
            st.error("Não foi possível processar a entrada informada.")
            st.caption(str(erro))
            st.stop()

        st.session_state["dict_processado_texto"] = texto_dict
        st.session_state["dict_processado_dados"] = dados
        st.session_state["dict_processado_df"] = df

    if (
        "dict_processado_df" not in st.session_state
        or st.session_state.get("dict_processado_texto") != texto_dict
    ):
        st.info("Informe um dict Python e clique em processar para converter.")
        return

    dados = st.session_state["dict_processado_dados"]
    df = st.session_state["dict_processado_df"]

    exibir_pre_visualizacao(df, "dict Python", "dict")
    exibir_download(df, "dict_python", ["json", "csv"], "dict", dados_json=dados)


def main():
    st.set_page_config(
        page_title="Conversor de Arquivos",
        page_icon=":page_facing_up:",
        layout="wide",
    )

    st.title("Conversor de Arquivos")
    st.write("Converta dict Python, CSV, JSON e XLSX com pré-visualização dos dados.")

    aba_upload, aba_dict = st.tabs(["Arquivos", "Dict Python"])

    with aba_upload:
        processar_upload()

    with aba_dict:
        processar_dict_python()


if __name__ == "__main__":
    main()
