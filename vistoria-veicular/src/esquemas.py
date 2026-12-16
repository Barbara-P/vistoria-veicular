"""Contratos Pydantic da vistoria: respostas da visão e laudo mostrado ao usuário."""
import re
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Regiao = Literal[
    "frente", "traseira", "lateral_esquerda", "lateral_direita",
    "frente_lateral_esquerda", "frente_lateral_direita",
    "traseira_lateral_esquerda", "traseira_lateral_direita",
    "pneu", "detalhe", "indefinida",
]

class ModeloEstrito(BaseModel):
    model_config = ConfigDict(extra="forbid")

class ValidacaoFoto(ModeloEstrito):
    foto: str = Field(description="Nome do arquivo analisado")
    e_automovel: bool = Field(description="É carro de passeio, SUV, picape ou utilitário leve")
    visivel: bool = Field(description="Imagem nítida, iluminada, enquadrada e sem obstrução que impeça avaliar")
    regiao: Regiao
    problema: str | None = Field(default=None, description="Problema objetivo da foto, ou null")
    como_corrigir: str | None = Field(default=None, description="Orientação curta para refazer, ou null")

class ResultadoValidacao(ModeloEstrito):
    fotos: list[ValidacaoFoto]
    mesmo_veiculo: Literal["sim", "nao", "incerto"] = Field(
        description="Se todas as fotos mostram o mesmo automóvel físico; incerto quando não for possível confirmar"
    )
    justificativa_consistencia: str = Field(description="Motivo visual conciso, sem mencionar nem transcrever placas")
    resumo: str = Field(description="Resumo em português do que foi reconhecido")

class Veiculo(ModeloEstrito):
    marca: str | None = None
    modelo: str | None = None
    cor: str | None = None
    carroceria: str | None = None
    ano_estimado: str | None = None
    confianca_dados: float = Field(ge=0, le=1)
    placa_visivel: bool

class DadosInformados(ModeloEstrito):
    """Identificação digitada na interface; permanece local e não vai ao modelo de visão."""
    nome_carro: str | None = None
    modelo: str | None = None
    ano: int | None = Field(default=None, ge=1900, le=2100)
    placa: str | None = None

    @field_validator("placa")
    @classmethod
    def validar_placa_local(cls, valor):
        """Normaliza a placa manual e aceita padrões brasileiro antigo ou Mercosul."""
        if valor is None or not str(valor).strip():
            return None
        texto = str(valor).strip().upper()
        normalizada = re.sub(r"[^A-Z0-9]", "", texto)
        padroes = (r"[A-Z]{3}[0-9]{4}", r"[A-Z]{3}[0-9][A-Z][0-9]{2}")
        if not any(re.fullmatch(padrao, normalizada) for padrao in padroes):
            raise ValueError("Informe uma placa brasileira válida com 7 caracteres alfanuméricos.")
        return texto

class AchadoIA(ModeloEstrito):
    foto_origem: str
    regiao: str
    tipo: str = Field(description="Ex.: amassado, risco, trinca, quebra, desgaste aparente")
    gravidade: Literal["leve", "moderada", "grave"]
    confianca: float = Field(ge=0, le=1)
    descricao: str

class AnaliseIA(ModeloEstrito):
    veiculo: Veiculo
    avarias: list[AchadoIA]
    observacoes: list[str] = Field(default_factory=list)

class Avaria(ModeloEstrito):
    foto_origem: str
    regiao: str
    tipo: str
    gravidade: Literal["leve", "moderada", "grave"]
    confianca: float = Field(ge=0, le=1)
    descricao: str
    criterio: str | None = None
    fonte: str | None = None
    requer_conferencia_manual: bool

class ComparacaoCampo(ModeloEstrito):
    campo: str
    informado: str | None
    estimado_visualmente: str | None
    status: Literal["confere", "divergencia", "nao_verificavel", "nao_informado"]
    observacao: str

class ComparacaoDados(ModeloEstrito):
    nome_marca: ComparacaoCampo
    modelo: ComparacaoCampo
    ano: ComparacaoCampo
    placa: ComparacaoCampo

class Laudo(ModeloEstrito):
    status: Literal["aprovada", "reenvio_necessario"]
    resultado_triagem: Literal["sem_avaria_aparente", "conferencia_humana", "reenvio_necessario"] = "reenvio_necessario"
    dados_informados: DadosInformados = Field(default_factory=DadosInformados)
    validacao_fotos: list[ValidacaoFoto]
    mesmo_veiculo: Literal["sim", "nao", "incerto"]
    justificativa_consistencia: str
    comparacao_dados: ComparacaoDados | None = None
    mensagem_usuario: str
    veiculo: Veiculo | None = None
    avarias: list[Avaria] = Field(default_factory=list)
    checklist_regioes: dict[str, Literal["sem_avaria_aparente", "com_avaria", "nao_avaliado"]]
    observacoes: list[str] = Field(default_factory=list)
    aviso: str
