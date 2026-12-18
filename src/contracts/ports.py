"""Interfaces (Ports) da arquitetura hexagonal.

Um motor privado de inteligência (heurísticas, regras de histórico ou IA)
deve implementar estes protocolos para ser plugado na API pública sem expor
código sensível no repositório aberto.
"""

from typing import List, Protocol, runtime_checkable
from .classification import (
    PedidoExecucaoClassificacao,
    PedidoRevisaoClassificacao,
    ResultadoClassificacaoAnual,
)
from .domain import AssociacaoGrupo, Pagamento, TransacaoBancaria


@runtime_checkable
class StatementParserPort(Protocol):
    """Porta para parsers de extratos bancários e relações de pagamento."""

    def parse_extrato(self, caminho_pdf: str) -> List[TransacaoBancaria]:
        """Extrai movimentações bancárias de um extrato oficial."""
        ...

    def parse_relacao_pagamentos(self, caminho_pdf: str) -> List[Pagamento]:
        """Extrai ordens/relações de pagamento do SIAFIC ou e-TCM."""
        ...


@runtime_checkable
class ReconcilerPort(Protocol):
    """Porta para o motor de conciliação bancária."""

    def obter_resumo(self, analise_id: str) -> dict:
        """Retorna KPIs consolidados da conciliação de uma análise."""
        ...

    def listar_associacoes(self, analise_id: str) -> List[AssociacaoGrupo]:
        """Lista os grupos de associação (1:1, 1:N, M:1, pendências)."""
        ...


@runtime_checkable
class ClassifierPort(Protocol):
    """Porta para o motor de classificação anual SUAS / AgilizaSUAS."""

    def executar_classificacao(
        self, analise_id: str, pedido: PedidoExecucaoClassificacao
    ) -> ResultadoClassificacaoAnual:
        """Executa o fechamento anual segundo a metodologia solicitada."""
        ...

    def obter_classificacao(self, analise_id: str, ano: int) -> ResultadoClassificacaoAnual:
        """Retorna o resultado consolidado da classificação anual."""
        ...

    def registrar_revisao(
        self, analise_id: str, ano: int, revisao: PedidoRevisaoClassificacao
    ) -> ResultadoClassificacaoAnual:
        """Aplica revisão manual documentada com evidência obrigatória."""
        ...
