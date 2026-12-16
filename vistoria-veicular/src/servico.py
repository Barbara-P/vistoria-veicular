"""Orquestra as etapas do produto sem depender da camada Streamlit."""
import json
from src.cliente import chamar_visao
from src.config import CONFIDENCIA_MINIMA
from src.esquemas import ResultadoValidacao, AnaliseIA, Avaria, DadosInformados, Laudo
from src.rag import criterio_para_avaria
from src.validacao import avaliar_portao, checklist_regioes, comparar_dados_informados
from src.prompts import carregar_prompt

AVISO = ("Pré-vistoria automatizada para triagem visual. Não é laudo oficial, não substitui vistoria "
         "presencial nem verifica funcionamento, estrutura oculta, documentação ou segurança mecânica.")

REGIOES_ESSENCIAIS = ("frente", "traseira", "lateral_esquerda", "lateral_direita")

def executar_vistoria(imagens: list[tuple[str, str]], dados_informados: DadosInformados | None = None):
    """Executa validação e análise; dados manuais nunca são enviados ao modelo de visão."""
    dados_informados = dados_informados or DadosInformados()
    nomes = [nome for nome, _ in imagens]
    prompt_validacao = carregar_prompt("validacao_fotos_v1").replace("{nomes_json}", json.dumps(nomes, ensure_ascii=False))
    validacao, _ = chamar_visao("validacao", prompt_validacao, imagens, ResultadoValidacao)
    aprovado, _, problemas = avaliar_portao(validacao, nomes)
    if not aprovado:
        mensagem = "As fotos precisam ser corrigidas antes da análise de avarias. " + " ".join(problemas)
        return Laudo(status="reenvio_necessario", validacao_fotos=validacao.fotos,
                     mesmo_veiculo=validacao.mesmo_veiculo,
                     justificativa_consistencia=validacao.justificativa_consistencia,
                     mensagem_usuario=mensagem, resultado_triagem="reenvio_necessario",
                     dados_informados=dados_informados, veiculo=None, comparacao_dados=None, avarias=[],
                     checklist_regioes={r: "nao_avaliado" for r in REGIOES_ESSENCIAIS},
                     observacoes=[validacao.resumo], aviso=AVISO)

    prompt_analise = carregar_prompt("analise_avarias_v1").replace("{nomes_json}", json.dumps(nomes, ensure_ascii=False))
    analise, _ = chamar_visao("analise_avarias", prompt_analise, imagens, AnaliseIA)
    avarias = []
    for achado in analise.avarias:
        criterio, fonte = criterio_para_avaria(achado)
        avarias.append(Avaria(**achado.model_dump(), criterio=criterio, fonte=fonte,
                              requer_conferencia_manual=achado.confianca < CONFIDENCIA_MINIMA))
    status_regioes = checklist_regioes(validacao, avarias)
    revisao = sum(a.requer_conferencia_manual for a in avarias)
    resultado_triagem = "conferencia_humana" if avarias else "sem_avaria_aparente"
    mensagem = (f"Fotos aceitas. Foram identificadas {len(avarias)} avaria(s) aparente(s); faça conferência humana."
                if avarias else "Fotos aceitas. Nenhuma avaria evidente foi identificada; isso não equivale a aprovação oficial.")
    if revisao:
        mensagem += f" {revisao} achado(s) têm confiança abaixo do limite configurado."
    comparacao = comparar_dados_informados(dados_informados, analise.veiculo)
    return Laudo(status="aprovada", validacao_fotos=validacao.fotos,
                 mesmo_veiculo=validacao.mesmo_veiculo,
                 justificativa_consistencia=validacao.justificativa_consistencia,
                 comparacao_dados=comparacao, mensagem_usuario=mensagem,
                 resultado_triagem=resultado_triagem, dados_informados=dados_informados,
                 veiculo=analise.veiculo, avarias=avarias, checklist_regioes=status_regioes,
                 observacoes=analise.observacoes, aviso=AVISO)
