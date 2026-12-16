"""Interface Streamlit para preencher a identificação, enviar várias fotos e consultar a pré-triagem."""
import io
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import streamlit as st
from PIL import Image, ImageOps
from src.config import API_KEY, LIMITE_FOTOS
from src.esquemas import DadosInformados, Laudo
from src.midia import preparar_uploads
from src.servico import executar_vistoria

st.set_page_config(page_title="Pré-vistoria de veículo por fotos", page_icon="🚘", layout="wide")
st.title("Pré-vistoria de veículo por fotos")
st.caption("Triagem visual experimental. Não substitui vistoria oficial, inspeção presencial nem avaliação mecânica.")
st.warning("As fotos selecionadas são enviadas ao provedor de IA configurado. Não envie rostos, documentos ou placas legíveis: cubra a placa na foto. A placa digitada nos campos abaixo é usada somente para exibição e comparação não visual no resultado/JSON; não é enviada ao modelo nem gravada nos logs.")

with st.sidebar:
    st.header("Como fotografar")
    st.markdown("1. Use boa iluminação e foco.\n2. Mostre o veículo inteiro.\n3. Envie frente, traseira e os dois lados.\n4. Inclua detalhes de pneus/danos se necessário.\n5. Cubra/desfoque a placa antes do upload.\n6. Todas as fotos devem ser do mesmo carro físico.")
    st.caption(f"Até {LIMITE_FOTOS} imagens por análise. JPG, PNG ou WEBP.")
    if not API_KEY:
        st.error("Configure OPENAI_API_KEY no arquivo .env antes de analisar.")

st.subheader("Identificação do veículo")
st.caption("Preencha as informações que deseja incluir no resultado. Elas não são enviadas ao modelo.")
c1, c2, c3, c4 = st.columns([1.4, 1.2, 0.7, 1.0])
with c1:
    nome_carro = st.text_input("Nome / marca do carro", placeholder="Ex.: Toyota", max_chars=80, key="nome_carro")
with c2:
    modelo = st.text_input("Modelo", placeholder="Ex.: Corolla", max_chars=80, key="modelo_carro")
with c3:
    ano_texto = st.text_input("Ano", placeholder="Ex.: 2020", max_chars=4, key="ano_carro")
with c4:
    placa = st.text_input("Placa", placeholder="ABC1D23", max_chars=10, key="placa_carro")

st.subheader("Fotos do veículo")
arquivos = st.file_uploader(
    "Adicione uma ou mais imagens (selecione vários arquivos ou use o seletor novamente)",
    type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True,
    help=f"Até {LIMITE_FOTOS} imagens; máximo de 12 MB cada. As miniaturas são apenas prévias quadradas.",
)
if arquivos:
    st.caption(f"{len(arquivos)} imagem(ns) selecionada(s). Para selecionar várias, use Ctrl (Windows) durante a seleção.")
    miniaturas = st.columns(min(len(arquivos), 6))
    for i, arquivo in enumerate(arquivos):
        with miniaturas[i % len(miniaturas)]:
            try:
                imagem = Image.open(io.BytesIO(arquivo.getvalue())).convert("RGB")
                quadrado = ImageOps.fit(imagem, (112, 112), method=Image.Resampling.LANCZOS)
                st.image(quadrado, caption=f"Foto {i + 1:02d}", width=112)
            except (OSError, ValueError):
                st.error(f"Foto {i + 1:02d}: arquivo não pôde ser pré-visualizado.")

if st.button("Validar imagens e gerar resultado", type="primary", disabled=not arquivos):
    st.session_state.pop("ultimo_laudo", None)
    try:
        ano = None
        if ano_texto.strip():
            if not ano_texto.strip().isdigit():
                raise ValueError("O ano deve conter quatro números, por exemplo 2020.")
            ano = int(ano_texto.strip())
        dados_informados = DadosInformados(
            nome_carro=nome_carro.strip() or None,
            modelo=modelo.strip() or None,
            ano=ano,
            placa=placa.strip() or None,
        )
        imagens = preparar_uploads(arquivos)
        with st.spinner("Validando as fotos, confirmando que mostram o mesmo carro e conferindo as quatro vistas essenciais..."):
            laudo = executar_vistoria(imagens, dados_informados=dados_informados)
        st.session_state["ultimo_laudo"] = laudo.model_dump(mode="json")
    except ValueError as erro:
        st.error(str(erro))
    except Exception as erro:
        st.error(f"Não foi possível concluir a pré-vistoria: {erro}")

if st.session_state.get("ultimo_laudo"):
    laudo = Laudo.model_validate(st.session_state["ultimo_laudo"])
    st.divider()
    st.subheader("Resultado da validação")
    if laudo.status == "aprovada":
        st.success("Fotos aprovadas para a análise visual. Isso não significa aprovação em uma vistoria oficial.")
        st.success("Consistência das imagens: o sistema estimou que todas mostram o mesmo veículo físico.")
    else:
        st.error("Fotos não aprovadas para análise. É necessário corrigir/reenvia-las.")
        rotulo_consistencia = {"nao": "Veículos diferentes", "incerto": "Identidade não confirmada", "sim": "Mesmo veículo"}[laudo.mesmo_veiculo]
        st.warning(f"Consistência das imagens: {rotulo_consistencia}. {laudo.justificativa_consistencia}")
    if laudo.resultado_triagem == "reenvio_necessario":
        st.error(laudo.mensagem_usuario)
    elif laudo.resultado_triagem == "conferencia_humana":
        st.warning(f"Resultado da pré-vistoria: requer conferência humana. {laudo.mensagem_usuario}")
    else:
        st.info("Resultado da pré-vistoria: nenhuma avaria evidente foi identificada nas imagens. Isso não é uma aprovação oficial nem comprova ausência de danos.")

    st.subheader("Informações cadastradas")
    dados = laudo.dados_informados
    identificacao = [
        {"Campo": "Nome / marca do carro", "Informação": dados.nome_carro or "Não informado"},
        {"Campo": "Modelo", "Informação": dados.modelo or "Não informado"},
        {"Campo": "Ano", "Informação": str(dados.ano) if dados.ano else "Não informado"},
        {"Campo": "Placa informada", "Informação": dados.placa or "Não informada"},
    ]
    st.dataframe(pd.DataFrame(identificacao), hide_index=True, use_container_width=True)
    st.caption("Essas informações são fornecidas manualmente; não foram verificadas em bases oficiais. A placa digitada não é transmitida ao modelo nem armazenada no log.")

    st.markdown("**O que o sistema reconheceu nas fotos**")
    st.dataframe(pd.DataFrame([f.model_dump() for f in laudo.validacao_fotos]), hide_index=True, use_container_width=True)
    st.caption("Os rótulos ‘Foto 01’, ‘Foto 02’ etc. correspondem à ordem de seleção; os nomes originais dos arquivos não são enviados ao modelo.")
    if laudo.veiculo:
        st.subheader("Estimativa visual do modelo")
        estimado = laudo.veiculo.model_dump()
        estimado["placa_visivel"] = "Sim (conteúdo não lido)" if estimado["placa_visivel"] else "Não detectada"
        ec1, ec2, ec3 = st.columns(3)
        for container, chave in zip((ec1, ec2, ec3), ("marca", "modelo", "cor")):
            container.metric(chave.title(), estimado.get(chave) or "Não identificado")
        st.caption(f"Carroceria: {estimado['carroceria'] or 'não identificada'} · Ano estimado: {estimado['ano_estimado'] or 'não estimado'} · Confiança: {estimado['confianca_dados']:.0%}. Trata-se de uma estimativa visual, não de identificação oficial.")
    if laudo.comparacao_dados:
        st.subheader("Comparação: informações digitadas × estimativa visual")
        nomes_status = {"confere": "Confere", "divergencia": "Divergência", "nao_verificavel": "Não verificável", "nao_informado": "Não informado"}
        linhas = []
        for comparacao in laudo.comparacao_dados.model_dump().values():
            linhas.append({
                "Campo": comparacao["campo"],
                "Informado": comparacao["informado"] or "Não informado",
                "Estimativa visual": comparacao["estimado_visualmente"] or "Não identificada",
                "Resultado": nomes_status[comparacao["status"]],
                "Observação": comparacao["observacao"],
            })
        st.dataframe(pd.DataFrame(linhas), hide_index=True, use_container_width=True)
        st.caption("Marca, modelo e ano são comparados somente quando há estimativa visual disponível. A placa não é lida por imagem; por isso não pode ser comparada visualmente. Divergências e estimativas devem ser conferidas por uma pessoa.")
    elif laudo.status == "reenvio_necessario":
        st.info("A estimativa visual e a comparação dos dados não foram executadas porque as fotos não passaram pela validação.")

    st.subheader("Checklist visual por região")
    st.dataframe(pd.DataFrame([{"Região": k.replace("_", " ").title(), "Status": v.replace("_", " ")} for k, v in laudo.checklist_regioes.items()]), hide_index=True, use_container_width=True)
    if laudo.avarias:
        st.subheader("Avarias aparentes")
        st.dataframe(pd.DataFrame([a.model_dump() for a in laudo.avarias]), hide_index=True, use_container_width=True)
        for i, avaria in enumerate(laudo.avarias, 1):
            with st.expander(f"Achado {i}: {avaria.tipo} · {avaria.gravidade}"):
                st.write(avaria.descricao)
                st.caption(f"Foto: {avaria.foto_origem} · Região: {avaria.regiao} · Confiança: {avaria.confianca:.0%}")
                if avaria.criterio:
                    st.info(f"Contexto {avaria.fonte}: {avaria.criterio}")
                if avaria.requer_conferencia_manual:
                    st.warning("Confiança menor que o limite configurado: conferir manualmente.")
    else:
        st.info("Nenhuma avaria evidente foi identificada nas fotos. Isso não comprova que o veículo não tenha danos.")
    if laudo.observacoes:
        st.subheader("Observações")
        for obs in laudo.observacoes:
            st.write(f"- {obs}")
    st.warning(laudo.aviso)
    with st.expander("Ver laudo completo em JSON"):
        st.json(laudo.model_dump(mode="json"))
    st.download_button("Baixar resultado em JSON", laudo.model_dump_json(indent=2), file_name="resultado_pre_vistoria.json", mime="application/json")

st.caption("O log técnico contém apenas métricas da execução. Identificação digitada, placa, fotos e respostas não são gravadas em logs/uso.csv.")
