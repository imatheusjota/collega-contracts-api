"""Rotas REST de conciliação bancária e consulta de transações."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from ..contracts import ReconcilerPort
from .schemas import ListaTransacoesResponse, StatusConciliacaoResumo, TransacaoItemDTO

router = APIRouter(prefix="/api/v1", tags=["Conciliação Bancária"])


def _fmt_brl(centavos: int) -> str:
    reais = centavos / 100.0
    s = f"{reais:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def get_reconciler() -> ReconcilerPort:
    """Dependência injetável (substituível pelo motor privado em produção)."""
    from .app import get_container
    return get_container().reconciler


@router.get("/analises/{analise_id}/resumo", response_model=StatusConciliacaoResumo)
def obter_resumo_conciliacao(
    analise_id: str,
    reconciler: ReconcilerPort = Depends(get_reconciler),
) -> StatusConciliacaoResumo:
    try:
        raw = reconciler.obter_resumo(analise_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    return StatusConciliacaoResumo(
        **raw,
        total_debitos_formatado=_fmt_brl(raw["total_debitos_centavos"]),
    )


@router.get("/analises/{analise_id}/transacoes", response_model=ListaTransacoesResponse)
def listar_transacoes_conciliadas(
    analise_id: str,
    resultado: Optional[str] = Query(default=None, description="Filtrar por ResultadoConciliacao"),
    reconciler: ReconcilerPort = Depends(get_reconciler),
) -> ListaTransacoesResponse:
    try:
        grupos = reconciler.listar_associacoes(analise_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None

    items = []
    for g in grupos:
        if resultado and g.resultado.value != resultado:
            continue
        procs = [p.numero_processo for p in g.pagamentos]
        for trx in g.transacoes:
            items.append(
                TransacaoItemDTO(
                    id=trx.id,
                    data=trx.data,
                    descricao=trx.descricao,
                    valor_centavos=trx.valor_centavos,
                    valor_formatado=_fmt_brl(trx.valor_centavos),
                    resultado=g.resultado.value,
                    regra_aplicada=g.regra_aplicada,
                    processos=procs,
                    justificativa=g.justificativa_maquina,
                )
            )
    return ListaTransacoesResponse(total=len(items), filtradas=len(items), transacoes=items)
