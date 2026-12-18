"""DTOs de entrada e saída HTTP da camada pública de API."""

from typing import List, Optional
from pydantic import BaseModel, Field


class StatusConciliacaoResumo(BaseModel):
    """Resumo executivo da conciliação bancária de uma análise."""

    analise_id: str
    municipio: str
    unidade_gestora: str
    conta_bancaria: str
    competencia: str
    total_debitos_centavos: int
    total_debitos_formatado: str
    total_transacoes: int
    conciliadas_diretas_qtd: int
    conciliadas_diretas_centavos: int
    conciliadas_diretas_percentual: float
    total_processos_unicos: int


class TransacaoItemDTO(BaseModel):
    """Item resumido de transação bancária para listagens e auditoria."""

    id: str
    data: str
    descricao: str
    valor_centavos: int
    valor_formatado: str
    resultado: str
    regra_aplicada: str
    processos: List[str] = Field(default_factory=list)
    justificativa: str


class ListaTransacoesResponse(BaseModel):
    """Resposta paginada/filtrada de transações conciliadas."""

    total: int
    filtradas: int
    transacoes: List[TransacaoItemDTO]


class HealthResponse(BaseModel):
    """Resposta de verificação de saúde e modo de execução da API."""

    status: str = "ok"
    service: str = "collega-contracts-api"
    version: str = "1.0.0"
    engine_mode: str = "demo_stub"
    private_intelligence_attached: bool = False
