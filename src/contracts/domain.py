"""Contratos de domínio para conciliação bancária e documental (SIAFIC / e-TCM).

Estes modelos definem a estrutura canônica de transações bancárias, pagamentos
orçamentários/extraorçamentários e grupos de associação auditáveis, sem expor
heurísticas proprietárias ou prompts de inteligência.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TipoRelacao(str, Enum):
    """Natureza orçamentária da relação de pagamento."""

    ORCAMENTARIO = "ORCAMENTARIO"
    EXTRAORCAMENTARIO = "EXTRAORCAMENTARIO"
    RESTOS_A_PAGAR = "RESTOS_A_PAGAR"


class TipoDocumento(str, Enum):
    """Tipos de documentos primários suportados pelo pipeline."""

    EXTRATO_BB = "EXTRATO_BB"
    EXTRATO_APLICACAO_BB = "EXTRATO_APLICACAO_BB"
    RELACAO_ORCAMENTARIA = "RELACAO_ORCAMENTARIA"
    RELACAO_EXTRAORCAMENTARIA = "RELACAO_EXTRAORCAMENTARIA"
    RESTOS_A_PAGAR = "RESTOS_A_PAGAR"
    COMPROVANTE_REPASSE = "COMPROVANTE_REPASSE"
    DESCONHECIDO = "DESCONHECIDO"


class StatusLeitura(str, Enum):
    """Estado de leitura/extração de um documento fonte."""

    PENDENTE = "PENDENTE"
    SUCESSO = "SUCESSO"
    AVISO = "AVISO"
    FALHA = "FALHA"


class ResultadoConciliacao(str, Enum):
    """Resultado do batimento entre débito bancário e relação contábil."""

    AGUARDANDO_DOCUMENTOS = "AGUARDANDO_DOCUMENTOS"
    CONCILIADO = "CONCILIADO"
    AMBIGUO = "AMBIGUO"
    SEM_CORRESPONDENCIA = "SEM_CORRESPONDENCIA"


class NaturezaMovimentacao(str, Enum):
    """Classificação financeira da movimentação no extrato bancário."""

    PAGAMENTO = "PAGAMENTO"
    ESTORNO = "ESTORNO"
    TRIBUTO_DARF = "TRIBUTO_DARF"
    TARIFA = "TARIFA"
    OUTRO = "OUTRO"


class OrigemAssociacao(str, Enum):
    """Indica se o vínculo foi produzido pelo motor ou por revisão humana."""

    AUTOMATICA = "AUTOMATICA"
    MANUAL = "MANUAL"


class SituacaoDocumental(str, Enum):
    """Estado de comprovação documental do processo de pagamento."""

    NAO_RECUPERADO = "NAO_RECUPERADO"
    RECUPERADO = "RECUPERADO"
    VERIFICADO = "VERIFICADO"
    NAO_APLICAVEL = "NAO_APLICAVEL"


class LimitacaoIdentificada(str, Enum):
    """Limitações explícitas detectadas durante a leitura documental."""

    NENHUMA = "NENHUMA"
    DOCUMENTO_AUSENTE = "DOCUMENTO_AUSENTE"
    LEITURA_INSUFICIENTE = "LEITURA_INSUFICIENTE"
    COMPETENCIA_COMPLEMENTAR_NECESSARIA = "COMPETENCIA_COMPLEMENTAR_NECESSARIA"
    DIVERGENCIA_VALOR = "DIVERGENCIA_VALOR"


class CausaProvavelPendencia(str, Enum):
    """Causas estruturais mapeadas para itens pendentes de conciliação."""

    ESTORNO_MULTIDIA = "ESTORNO_MULTIDIA"
    LOTE_MONOCREDOR = "LOTE_MONOCREDOR"
    GLIFO_LEITURA_DIVERGENTE = "GLIFO_LEITURA_DIVERGENTE"
    RETENCAO_NAO_COMPENSADA = "RETENCAO_NAO_COMPENSADA"
    RESTOS_A_PAGAR_EXTERNO = "RESTOS_A_PAGAR_EXTERNO"
    TRANSFERENCIA_INTERNA = "TRANSFERENCIA_INTERNA"
    DESCONHECIDA = "DESCONHECIDA"


class DiagnosticoPendencia(BaseModel):
    """Diagnóstico estruturado para pendência em aberto."""

    causa: CausaProvavelPendencia
    confianca: float = Field(default=1.0, ge=0.0, le=1.0)
    explicacao: str
    acao_recomendada: str
    processos_sugeridos: List[str] = Field(default_factory=list)
    etapa: Optional[str] = None


class TransacaoBancaria(BaseModel):
    """Movimentação extraída do extrato bancário oficial."""

    id: str
    data: str  # YYYY-MM-DD
    descricao: str
    documento: Optional[str] = None
    valor_centavos: int = Field(ge=0, description="Magnitude positiva do débito em centavos.")
    contraparte_docs: List[str] = Field(default_factory=list)
    pagina: int = Field(default=1, ge=1)
    confianca: float = Field(default=1.0, ge=0.0, le=1.0)
    devolvida_estornada: bool = False
    conta_corrente: Optional[str] = None
    origem_arquivo: Optional[str] = None
    leitura_valida: bool = True
    avisos_leitura: List[str] = Field(default_factory=list)
    sinal: str = "D"


class Pagamento(BaseModel):
    """Registro de pagamento extraído de relação orçamentária, extra ou RAP."""

    id: str
    data: str  # YYYY-MM-DD
    empenho: str
    credor_nome: str
    credor_doc: Optional[str] = None
    numero_processo: str
    chave_processo: str
    acao_orcamentaria: Optional[str] = None
    fonte_recurso: str = "1500"
    elemento: str = "-"
    categoria: str = "Outros"
    historico: Optional[str] = None
    conta_corrente: Optional[str] = None
    valor_liquido_centavos: int = Field(ge=0)
    valor_retido_centavos: int = Field(default=0, ge=0)
    valor_bruto_centavos: int = Field(ge=0)
    tipo_relacao: TipoRelacao
    pagina: int = Field(default=1, ge=1)
    origem_arquivo: Optional[str] = None


class CandidatoConciliacao(BaseModel):
    """Candidato de vínculo (1:1, 1:N, M:1 ou M:N) avaliado por pontuação."""

    id: str
    transacoes_ids: List[str]
    pagamentos_ids: List[str]
    score_valor: int
    score_data: int
    score_identidade: int
    score_total: int
    restricoes_aplicadas: List[str] = Field(default_factory=list)
    requer_evidencia: bool = False


class AssociacaoGrupo(BaseModel):
    """Associação consolidada e auditável entre extrato e pagamentos."""

    id: str
    analise_id: str
    processamento_id: str
    resultado: ResultadoConciliacao
    natureza: NaturezaMovimentacao
    origem: OrigemAssociacao = OrigemAssociacao.AUTOMATICA
    regra_aplicada: str
    situacao_documental: SituacaoDocumental = SituacaoDocumental.NAO_APLICAVEL
    limitacoes: List[LimitacaoIdentificada] = Field(default_factory=list)
    diferenca_centavos: int = 0
    justificativa_maquina: str
    transacoes: List[TransacaoBancaria] = Field(default_factory=list)
    pagamentos: List[Pagamento] = Field(default_factory=list)
    evidencias: List[Dict[str, Any]] = Field(default_factory=list)
    diagnostico: Optional[DiagnosticoPendencia] = None
