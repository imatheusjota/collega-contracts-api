"""Rotas REST de classificação anual SUAS / AgilizaSUAS."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from ..contracts import (
    BlocoAgilizaSUAS,
    ClassifierPort,
    PedidoExecucaoClassificacao,
    PedidoRevisaoClassificacao,
    ResultadoClassificacaoAnual,
)

router = APIRouter(prefix="/api/v1", tags=["Classificação Anual AgilizaSUAS"])


def get_classifier() -> ClassifierPort:
    """Dependência injetável (substituível pelo motor privado em produção)."""
    from .app import get_container
    return get_container().classifier


@router.get("/classificacao-anual/blocos", response_model=List[str])
def listar_blocos_oficiais() -> List[str]:
    """Lista a taxonomia oficial de blocos do AgilizaSUAS."""
    return [b.value for b in BlocoAgilizaSUAS]


@router.post("/analises/{analise_id}/classificacao-anual", response_model=ResultadoClassificacaoAnual)
def executar_classificacao_anual(
    analise_id: str,
    pedido: PedidoExecucaoClassificacao,
    classifier: ClassifierPort = Depends(get_classifier),
) -> ResultadoClassificacaoAnual:
    try:
        res = classifier.executar_classificacao(analise_id, pedido)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    if not res.fechamento_consistente():
        raise HTTPException(status_code=500, detail="Invariante de fechamento 100% violada.")
    return res


@router.get("/analises/{analise_id}/classificacao-anual/{ano}", response_model=ResultadoClassificacaoAnual)
def obter_classificacao_anual(
    analise_id: str,
    ano: int,
    classifier: ClassifierPort = Depends(get_classifier),
) -> ResultadoClassificacaoAnual:
    try:
        return classifier.obter_classificacao(analise_id, ano)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None


@router.post("/analises/{analise_id}/classificacao-anual/{ano}/revisoes", response_model=ResultadoClassificacaoAnual)
def registrar_revisao_classificacao(
    analise_id: str,
    ano: int,
    revisao: PedidoRevisaoClassificacao,
    classifier: ClassifierPort = Depends(get_classifier),
) -> ResultadoClassificacaoAnual:
    try:
        return classifier.registrar_revisao(analise_id, ano, revisao)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
