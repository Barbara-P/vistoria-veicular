import pytest
from src.esquemas import ResultadoValidacao, ValidacaoFoto, AnaliseIA, Veiculo, AchadoIA, DadosInformados
from src.validacao import avaliar_portao, checklist_regioes, comparar_dados_informados
from src.rag import recuperar, criterio_para_avaria
from src.cliente import _cota_esgotada


def resultado(regioes, carros=None, visiveis=None, mesmo_veiculo="sim", justificativa="Detalhes visuais compatíveis"):
    carros = carros or [True] * len(regioes)
    visiveis = visiveis or [True] * len(regioes)
    fotos = [ValidacaoFoto(foto=f"f{i}.jpg", e_automovel=carros[i], visivel=visiveis[i], regiao=regiao,
        problema=None if carros[i] and visiveis[i] else "imagem inválida",
        como_corrigir=None if carros[i] and visiveis[i] else "refaça com boa luz") for i, regiao in enumerate(regioes)]
    return ResultadoValidacao(fotos=fotos, mesmo_veiculo=mesmo_veiculo,
                              justificativa_consistencia=justificativa, resumo="teste")


def test_cobertura_total_aprova():
    saida = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"])
    assert avaliar_portao(saida, [f"f{i}.jpg" for i in range(4)])[0]


def test_diagonais_combinadas_cobrem_quatro_vistas():
    saida = resultado(["frente_lateral_esquerda", "traseira_lateral_direita"])
    assert avaliar_portao(saida, ["f0.jpg", "f1.jpg"])[0]


def test_falta_de_regiao_bloqueia():
    saida = resultado(["frente", "traseira", "lateral_esquerda"])
    aprovado, faltantes, _ = avaliar_portao(saida, [f"f{i}.jpg" for i in range(3)])
    assert not aprovado and faltantes == ["lateral_direita"]


@pytest.mark.parametrize("carros,visiveis", [([False, True, True, True], None), (None, [True, False, True, True])])
def test_foto_nao_automovel_ou_ilegivel_bloqueia(carros, visiveis):
    saida = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"], carros, visiveis)
    assert not avaliar_portao(saida, [f"f{i}.jpg" for i in range(4)])[0]


def test_divergencia_entre_arquivos_e_resposta_bloqueia():
    saida = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"])
    assert not avaliar_portao(saida, ["outro.jpg"] * 4)[0]


@pytest.mark.parametrize("estado", ["nao", "incerto"])
def test_veiculos_diferentes_ou_identidade_incerta_bloqueia(estado):
    saida = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"],
                      mesmo_veiculo=estado, justificativa="Há diferenças entre as rodas.")
    aprovado, _, erros = avaliar_portao(saida, [f"f{i}.jpg" for i in range(4)])
    assert not aprovado
    assert any("veículo" in erro.lower() or "carro" in erro.lower() for erro in erros)


def test_rag_recupera_referencia_de_pneus():
    itens = recuperar("pneu desgaste condição de segurança fabricante")
    assert itens and itens[0]["id"] == "C05"


def test_rag_recupera_qualidade_de_foto():
    itens = recuperar("foto desfocada foco nitidez")
    assert itens and itens[0]["id"] == "C01"


def test_limite_confianca_e_validado():
    with pytest.raises(Exception):
        AchadoIA(foto_origem="f.jpg", regiao="lateral", tipo="risco", gravidade="leve", confianca=1.1, descricao="x")


def test_achado_e_enriquecido_com_criterio_citavel():
    achado = AchadoIA(foto_origem="f.jpg", regiao="pneu", tipo="desgaste", gravidade="moderada", confianca=0.9, descricao="Pneu com desgaste visível")
    criterio, fonte = criterio_para_avaria(achado)
    assert criterio and "[C05]" in criterio
    assert fonte and "[C05]" in fonte


def test_checklist_nao_confunde_vista_nao_coberta_com_sem_dano():
    saida = resultado(["frente", "traseira", "lateral_esquerda"])
    mapa = checklist_regioes(saida, [])
    assert mapa["lateral_direita"] == "nao_avaliado"
    assert mapa["frente"] == "sem_avaria_aparente"


def test_checklist_marca_lateral_danificada_por_descricao_natural():
    saida = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"])
    avaria = AchadoIA(foto_origem="f0.jpg", regiao="porta do lado direito", tipo="amassado", gravidade="leve", confianca=0.8, descricao="amassado")
    mapa = checklist_regioes(saida, [avaria])
    assert mapa["lateral_direita"] == "com_avaria"


def test_veiculo_requer_confianca_limitada():
    with pytest.raises(Exception):
        Veiculo(marca=None, modelo=None, cor=None, carroceria=None, ano_estimado=None, confianca_dados=-0.1, placa_visivel=False)


def test_placa_digitada_e_normalizada_e_validada_localmente():
    dados = DadosInformados(nome_carro="Toyota", modelo="Corolla", ano=2020, placa="abc-1d23")
    assert dados.placa == "ABC-1D23"
    with pytest.raises(Exception):
        DadosInformados(placa="123")


def test_comparacao_marca_modelo_ano_confere_e_placa_nao_verificavel():
    dados = DadosInformados(nome_carro="Tóyota", modelo="Corolla", ano=2020, placa="ABC1D23")
    veiculo = Veiculo(marca="Toyota", modelo="Corolla", cor="prata", carroceria="sedã", ano_estimado="2019-2021",
                      confianca_dados=0.8, placa_visivel=True)
    comparacao = comparar_dados_informados(dados, veiculo)
    assert comparacao.nome_marca.status == "confere"
    assert comparacao.modelo.status == "confere"
    assert comparacao.ano.status == "confere"
    assert comparacao.placa.status == "nao_verificavel"
    assert "não faz leitura" in comparacao.placa.observacao


def test_comparacao_aponta_divergencias_e_dado_visual_indisponivel():
    dados = DadosInformados(nome_carro="Honda", modelo="Civic", ano=2020)
    veiculo = Veiculo(marca="Toyota", modelo="Corolla", cor=None, carroceria=None, ano_estimado=None,
                      confianca_dados=0.6, placa_visivel=False)
    comparacao = comparar_dados_informados(dados, veiculo)
    assert comparacao.nome_marca.status == "divergencia"
    assert comparacao.modelo.status == "divergencia"
    assert comparacao.ano.status == "nao_verificavel"


@pytest.mark.parametrize("codigo,mensagem,esperado", [
    ("insufficient_quota", "You exceeded your current quota", True),
    ("rate_limit_exceeded", "Requests per minute limit reached", False),
])
def test_classifica_respostas_429_sem_chamar_api(codigo, mensagem, esperado):
    class RespostaFalsa:
        def json(self):
            return {"error": {"code": codigo, "message": mensagem}}
    class ErroFalso:
        response = RespostaFalsa()
    assert _cota_esgotada(ErroFalso()) is esperado


def test_servico_bloqueia_analise_quando_portao_reprova(monkeypatch):
    import src.servico as servico
    chamadas = []
    validacao = resultado(["frente", "traseira", "lateral_esquerda"])
    monkeypatch.setattr(servico, "chamar_visao", lambda etapa, *args: (chamadas.append(etapa) or validacao, {"etapa": etapa, "modelo": "teste"}))
    laudo = servico.executar_vistoria([(f"f{i}.jpg", "data:image/jpeg;base64,AA==") for i in range(3)])
    assert laudo.status == "reenvio_necessario"
    assert chamadas == ["validacao"]
    assert laudo.veiculo is None and not laudo.avarias


def test_servico_bloqueia_analise_quando_as_fotos_sao_de_carros_diferentes(monkeypatch):
    import src.servico as servico
    chamadas = []
    validacao = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"], mesmo_veiculo="nao",
                          justificativa="As rodas e o formato traseiro diferem.")
    monkeypatch.setattr(servico, "chamar_visao", lambda etapa, *args: (chamadas.append(etapa) or validacao, {"etapa": etapa, "modelo": "teste"}))
    laudo = servico.executar_vistoria([(f"f{i}.jpg", "data:image/jpeg;base64,AA==") for i in range(4)])
    assert laudo.status == "reenvio_necessario"
    assert laudo.mesmo_veiculo == "nao"
    assert chamadas == ["validacao"]


def test_servico_anexa_rag_comparacao_e_revisao_humana_sem_metricas_no_laudo(monkeypatch):
    import src.servico as servico
    validacao = resultado(["frente", "traseira", "lateral_esquerda", "lateral_direita"])
    prompts = []
    analise = AnaliseIA(
        veiculo=Veiculo(marca="Toyota", modelo="Corolla", cor="azul", carroceria="hatch", ano_estimado="2020", confianca_dados=0.8, placa_visivel=False),
        avarias=[
            AchadoIA(foto_origem="f0.jpg", regiao="pneu", tipo="desgaste", gravidade="moderada", confianca=0.4, descricao="Desgaste visível"),
            AchadoIA(foto_origem="f1.jpg", regiao="porta dianteira", tipo="amassado por colisão", gravidade="grave", confianca=0.9, descricao="Amassado visível na porta dianteira"),
        ],
        observacoes=[],
    )
    def simular(etapa, instrucao, *args):
        prompts.append(instrucao)
        return (validacao if etapa == "validacao" else analise), {"etapa": etapa, "modelo": "teste"}
    monkeypatch.setattr(servico, "chamar_visao", simular)
    informados = DadosInformados(nome_carro="Toyota", modelo="Corolla", ano=2020, placa="ABC1D23")
    laudo = servico.executar_vistoria([(f"f{i}.jpg", "data:image/jpeg;base64,AA==") for i in range(4)], informados)
    assert laudo.status == "aprovada"
    assert laudo.resultado_triagem == "conferencia_humana"
    assert laudo.dados_informados.placa == "ABC1D23"
    assert laudo.avarias[0].requer_conferencia_manual is True
    assert laudo.status == "aprovada" and laudo.avarias[1].tipo == "amassado por colisão"
    assert "[C05]" in laudo.avarias[0].criterio
    assert laudo.comparacao_dados.nome_marca.status == "confere"
    assert laudo.comparacao_dados.modelo.status == "confere"
    assert laudo.comparacao_dados.ano.status == "confere"
    assert laudo.comparacao_dados.placa.status == "nao_verificavel"
    assert "metricas" not in laudo.model_dump()
    assert all("ABC1D23" not in prompt and "Toyota" not in prompt for prompt in prompts)
