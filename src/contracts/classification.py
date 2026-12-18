"""Contratos de classificação anual de despesas para prestação de contas SUAS/AgilizaSUAS.

Define a taxonomia de blocos do AgilizaSUAS, a distinção metodológica entre
Modelo A (QDD puro) e Modelo B (Histórico > QDD + Isolamento de Compartilhadas),
e os contratos de evidência documental e revisão manual auditável.
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class BlocoAgilizaSUAS(str, Enum):
    """Grupos (blocos) de consolidação de despesas do FMAS no AgilizaSUAS."""

    MANUTENCAO_FMAS = "Manutenção e Gestão do FMAS"
    PROTECAO_BASICA = "Proteção Social Básica"
    PROTECAO_ESPECIAL = "Proteção Social Especial"
    BENEFICIOS_EVENTUAIS = "Benefícios Eventuais"
    CONSELHO_TUTELAR = "Conselho Tutelar"
    BOLSA_FAMILIA_CADUNICO = "Bolsa Família e CadÚnico"
    GRUPO_PROGRAMAS = "Manutenção das Ações do Grupo Programas"
    DEFESA_CIVIL = "Defesa Civil"


class MetodologiaClassificacao(str, Enum):
    """Critério contábil-documental utilizado para classificar os blocos."""

    MODELO_A_QDD = "MODELO_A_QDD"
    MODELO_B_HISTORICO_SOBRE_QDD = "MODELO_B_HISTORICO_SOBRE_QDD"


class EstadoClassificacao(str, Enum):
    """Estado de classificação de cada lançamento financeiro anual."""

    CLASSIFICADO_REGRA_DOCUMENTAL = "CLASSIFICADO_REGRA_DOCUMENTAL"
    CLASSIFICADO_REVISAO_HUMANA = "CLASSIFICADO_REVISAO_HUMANA"
    COMPARTILHADO_MANUTENCAO = "COMPARTILHADO_MANUTENCAO"
    ESTORNO_SEPARADO = "ESTORNO_SEPARADO"
    A_CLASSIFICAR = "A_CLASSIFICAR"


class EvidenciaDocumental(BaseModel):
    """Trecho documental primário que comprova a classificação de uma parcela."""

    model_config = ConfigDict(extra="forbid")

    documento_id: str = Field(min_length=1, max_length=128)
    pagina: int = Field(ge=1, le=10000)
    campo: str = Field(default="historico", max_length=64)
    trecho: str = Field(min_length=12, max_length=6000)

    @field_validator("trecho")
    @classmethod
    def trecho_significativo(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 12:
            raise ValueError("Informe um trecho documental com pelo menos 12 caracteres.")
        return cleaned


class ParcelaClassificacao(BaseModel):
    """Parcela individual classificada (um débito bancário pode conter 1..N parcelas)."""

    pagamento_id: Optional[str] = None
    processo: Optional[str] = None
    acao_qdd: Optional[str] = None
    fonte_recurso: str = "1500"
    valor_centavos: int = Field(gt=0)
    bloco_qdd: BlocoAgilizaSUAS
    bloco_final: BlocoAgilizaSUAS
    categoria: str
    subcategoria: str
    estado: EstadoClassificacao
    metodo: str
    alvos_compartilhados: List[BlocoAgilizaSUAS] = Field(default_factory=list)
    evidencias: List[EvidenciaDocumental] = Field(default_factory=list)


class LancamentoClassificado(BaseModel):
    """Lançamento bancário consolidado na classificação anual."""

    transacao_id: str
    associacao_id: str
    data: str  # YYYY-MM-DD
    valor_centavos: int = Field(ge=0)
    descricao: str
    estado: EstadoClassificacao
    motivo: Optional[str] = None
    parcelas: List[ParcelaClassificacao] = Field(default_factory=list)


class ResumoBlocoAgilizaSUAS(BaseModel):
    """Totalizador por bloco comparando QDD (Modelo A) vs. Histórico (Modelo B)."""

    bloco: BlocoAgilizaSUAS
    valor_qdd_centavos: int = Field(ge=0)
    valor_modelo_b_centavos: int = Field(ge=0)
    diferenca_centavos: int
    percentual_exercicio: float = Field(ge=0.0, le=100.0)


class ResultadoClassificacaoAnual(BaseModel):
    """Contrato completo do fechamento anual pronto para o AgilizaSUAS."""

    analise_id: str
    municipio: str
    conta_corrente: str
    ano: int = Field(ge=1900, le=2100)
    metodologia: MetodologiaClassificacao = MetodologiaClassificacao.MODELO_B_HISTORICO_SOBRE_QDD
    total_despesas_centavos: int = Field(ge=0)
    total_nao_despesa_centavos: int = Field(default=0, ge=0)
    blocos: List[ResumoBlocoAgilizaSUAS] = Field(default_factory=list)
    lancamentos: List[LancamentoClassificado] = Field(default_factory=list)

    def fechamento_consistente(self) -> bool:
        """Verifica a invariante contábil: soma dos blocos == total de despesas."""
        soma_blocos = sum(b.valor_modelo_b_centavos for b in self.blocos)
        return soma_blocos == self.total_despesas_centavos


class PedidoExecucaoClassificacao(BaseModel):
    """Payload para disparar uma execução de classificação anual."""

    model_config = ConfigDict(extra="forbid")

    ano: int = Field(ge=1900, le=2100)
    processamento_id: Optional[str] = None
    metodologia: MetodologiaClassificacao = MetodologiaClassificacao.MODELO_B_HISTORICO_SOBRE_QDD
    usar_ia: bool = False


class ParcelaRevisao(BaseModel):
    """Parcela enviada em revisão humana documentada."""

    model_config = ConfigDict(extra="forbid")

    pagamento_id: str = Field(min_length=1, max_length=200)
    valor_centavos: int = Field(gt=0)
    bloco_final: BlocoAgilizaSUAS
    categoria: str
    subcategoria: str
    evidencia_natureza: EvidenciaDocumental


class PedidoRevisaoClassificacao(BaseModel):
    """Payload para revisão manual auditável de um lançamento classificado."""

    model_config = ConfigDict(extra="forbid")

    pedido_id: str = Field(pattern=r"^[A-Za-z0-9_-]{8,100}$")
    transacao_id: str
    justificativa: str = Field(min_length=12, max_length=2000)
    autor_informado: Optional[str] = Field(default=None, max_length=160)
    parcelas: List[ParcelaRevisao] = Field(min_length=1, max_length=100)

    @field_validator("justificativa")
    @classmethod
    def justificativa_significativa(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 12:
            raise ValueError("Informe uma justificativa com pelo menos 12 caracteres.")
        return cleaned
