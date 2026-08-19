import io
import json

import pandas as pd
import streamlit as st


FORMATOS_SUPORTADOS = {
    "csv": "CSV",
    "json": "JSON",
    "parquet": "Parquet",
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
        return pd.json_normalize(dados_json)

    if formato == "parquet":
        return pd.read_parquet(arquivo)

    raise ValueError("Formato de arquivo não suportado.")


def converter_dataframe(df, formato_saida):
    buffer = io.BytesIO()

    if formato_saida == "csv":
        conteudo = df.to_csv(index=False).encode("utf-8")
        return conteudo, "text/csv", "csv"

    if formato_saida == "json":
        registros = df.to_dict(orient="records")
        conteudo_json = json.dumps(registros, ensure_ascii=False, indent=2)
        return conteudo_json.encode("utf-8"), "application/json", "json"

    if formato_saida == "parquet":
        df.to_parquet(buffer, index=False)
        buffer.seek(0)
        return (
            buffer.getvalue(),
            "application/octet-stream",
            "parquet",
        )

    raise ValueError("Formato de saída não suportado.")


def nome_download(nome_original, extensao_saida):
    nome_base = "arquivo_convertido"
    if nome_original and "." in nome_original:
        nome_base = nome_original.rsplit(".", 1)[0]
    elif nome_original:
        nome_base = nome_original
    return f"{nome_base}_convertido.{extensao_saida}"


def main():
    st.set_page_config(
        page_title="Conversor de Arquivos",
        page_icon=":page_facing_up:",
        layout="wide",
    )

    st.title("Conversor de Arquivos")
    st.write("Converta arquivos CSV, JSON e Parquet com pré-visualização dos dados.")

    arquivo_enviado = st.file_uploader(
        "Envie um arquivo",
        type=list(FORMATOS_SUPORTADOS.keys()),
        help="Formatos aceitos: CSV, JSON e Parquet.",
    )

    if not arquivo_enviado:
        st.info("Envie um arquivo para iniciar a conversão.")
        st.stop()

    extensao = obter_extensao(arquivo_enviado.name)

    if extensao not in FORMATOS_SUPORTADOS:
        st.error("Formato inválido. Envie um arquivo CSV, JSON ou Parquet.")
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
            "Não foi possível processar arquivos Parquet. "
            "Verifique se as dependências estão instaladas corretamente."
        )
        st.caption(str(erro))
        st.stop()
    except Exception as erro:
        st.error("Não foi possível ler o arquivo enviado.")
        st.caption(str(erro))
        st.stop()

    if df.empty:
        st.warning("O arquivo foi carregado, mas não contém dados para conversão.")
        st.stop()

    st.success(f"Arquivo carregado como {FORMATOS_SUPORTADOS[extensao]}.")

    colunas_metricas = st.columns(3)
    colunas_metricas[0].metric("Linhas", f"{len(df):,}".replace(",", "."))
    colunas_metricas[1].metric("Colunas", f"{len(df.columns):,}".replace(",", "."))
    colunas_metricas[2].metric("Formato original", FORMATOS_SUPORTADOS[extensao])

    st.subheader("Pré-visualização dos dados")
    maximo_pre_visualizacao = min(100, len(df))
    quantidade_linhas = st.slider(
        "Quantidade de linhas na pré-visualização",
        min_value=1,
        max_value=maximo_pre_visualizacao,
        value=min(10, maximo_pre_visualizacao),
    )
    st.dataframe(df.head(quantidade_linhas), use_container_width=True)

    st.subheader("Configurações da conversão")
    formato_saida_label = st.selectbox(
        "Escolha o formato de saída",
        options=list(FORMATOS_SUPORTADOS.values()),
        index=0,
    )
    formato_saida = {
        nome_legivel: extensao_arquivo
        for extensao_arquivo, nome_legivel in FORMATOS_SUPORTADOS.items()
    }[formato_saida_label]

    try:
        conteudo_convertido, mime_type, extensao_download = converter_dataframe(
            df,
            formato_saida,
        )
    except ImportError as erro:
        st.error(
            "Não foi possível gerar o arquivo Parquet. "
            "Verifique se as dependências estão instaladas corretamente."
        )
        st.caption(str(erro))
        st.stop()
    except Exception as erro:
        st.error("Não foi possível converter o arquivo.")
        st.caption(str(erro))
        st.stop()

    st.download_button(
        label="Baixar arquivo convertido",
        data=conteudo_convertido,
        file_name=nome_download(arquivo_enviado.name, extensao_download),
        mime=mime_type,
    )


if __name__ == "__main__":
    main()
