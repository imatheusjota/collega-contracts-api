"""Adaptador demonstrativo com dados sintéticos e anonimizados.

Serve para validar os contratos REST, testar invariantes contábeis (Δ = 0)
e demonstrar o funcionamento da API pública sem expor regras privadas ou
dados reais de municípios.
"""

from copy import deepcopy
from typing import Dict, List
from ..contracts import (
    AssociacaoGrupo,
    BlocoAgilizaSUAS,
    EstadoClassificacao,
    EvidenciaDocumental,
    LancamentoClassificado,
    MetodologiaClassificacao,
    NaturezaMovimentacao,
    OrigemAssociacao,
    Pagamento,
    ParcelaClassificacao,
    PedidoExecucaoClassificacao,
    PedidoRevisaoClassificacao,
    ResultadoClassificacaoAnual,
    ResultadoConciliacao,
    ResumoBlocoAgilizaSUAS,
    SituacaoDocumental,
    TipoRelacao,
    TransacaoBancaria,
)


def _seed_associacoes() -> List[AssociacaoGrupo]:
    return [
        AssociacaoGrupo(
            id="asc_demo_001",
            analise_id="ana_demo_2025",
            processamento_id="proc_demo_v1",
            resultado=ResultadoConciliacao.CONCILIADO,
            natureza=NaturezaMovimentacao.PAGAMENTO,
            origem=OrigemAssociacao.AUTOMATICA,
            regra_aplicada="CONCILIADO_1_1_EXATO",
            situacao_documental=SituacaoDocumental.VERIFICADO,
            justificativa_maquina="Correspondência exata entre débito bancário e processo 101 (CRAS).",
            transacoes=[
                TransacaoBancaria(
                    id="trx_demo_001",
                    data="2025-03-10",
                    descricao="TED FORNECEDOR ALIMENTOS EXEMPLO LTDA",
                    documento="31001",
                    valor_centavos=1250000,
                    conta_corrente="00.000-0",
                )
            ],
            pagamentos=[
                Pagamento(
                    id="pag_demo_001",
                    data="2025-03-10",
                    empenho="15/1",
                    credor_nome="FORNECEDOR ALIMENTOS EXEMPLO LTDA",
                    credor_doc="00000000000100",
                    numero_processo="101",
                    chave_processo="2025:101",
                    acao_orcamentaria="2.064",
                    fonte_recurso="1500",
                    elemento="3.3.90.30.00",
                    categoria="Gêneros de Alimentação",
                    historico="Aquisição de gêneros alimentícios para atendimento ao CRAS Sede.",
                    valor_liquido_centavos=1250000,
                    valor_retido_centavos=0,
                    valor_bruto_centavos=1250000,
                    tipo_relacao=TipoRelacao.ORCAMENTARIO,
                )
            ],
        ),
        AssociacaoGrupo(
            id="asc_demo_002",
            analise_id="ana_demo_2025",
            processamento_id="proc_demo_v1",
            resultado=ResultadoConciliacao.CONCILIADO,
            natureza=NaturezaMovimentacao.PAGAMENTO,
            origem=OrigemAssociacao.AUTOMATICA,
            regra_aplicada="CONCILIADO_1_1_EXATO",
            situacao_documental=SituacaoDocumental.VERIFICADO,
            justificativa_maquina="Correspondência exata para fatura compartilhada (CRAS e CREAS).",
            transacoes=[
                TransacaoBancaria(
                    id="trx_demo_002",
                    data="2025-03-15",
                    descricao="DEB CONCESSIONARIA AGUA EXEMPLO",
                    documento="31502",
                    valor_centavos=320000,
                    conta_corrente="00.000-0",
                )
            ],
            pagamentos=[
                Pagamento(
                    id="pag_demo_002",
                    data="2025-03-15",
                    empenho="2/5",
                    credor_nome="CONCESSIONARIA DE AGUA EXEMPLO S/A",
                    credor_doc="00000000000200",
                    numero_processo="202",
                    chave_processo="2025:202",
                    acao_orcamentaria="2.064",
                    fonte_recurso="1500",
                    elemento="3.3.90.39.00",
                    categoria="Conta de Água e Esgoto",
                    historico="Fornecimento de água potável para sede do CRAS e sede do CREAS.",
                    valor_liquido_centavos=320000,
                    valor_retido_centavos=0,
                    valor_bruto_centavos=320000,
                    tipo_relacao=TipoRelacao.ORCAMENTARIO,
                )
            ],
        ),
    ]


class DemoReconcilerAdapter:
    """Implementação sintética de ReconcilerPort para demonstração e testes."""

    def __init__(self) -> None:
        self._data: Dict[str, List[AssociacaoGrupo]] = {"ana_demo_2025": _seed_associacoes()}

    def obter_resumo(self, analise_id: str) -> dict:
        grupos = self._data.get(analise_id)
        if grupos is None:
            raise LookupError(f"Análise '{analise_id}' não encontrada no ambiente demonstrativo.")
        total_cent = sum(t.valor_centavos for g in grupos for t in g.transacoes)
        conc_cent = sum(
            t.valor_centavos
            for g in grupos
            if g.resultado == ResultadoConciliacao.CONCILIADO
            for t in g.transacoes
        )
        qtd_trx = sum(len(g.transacoes) for g in grupos)
        return {
            "analise_id": analise_id,
            "municipio": "Município Exemplo - BA",
            "unidade_gestora": "FMAS - Fundo Municipal de Assistência Social",
            "conta_bancaria": "Banco Exemplo • C/C 00.000-0 (Fonte 1500)",
            "competencia": "03/2025",
            "total_debitos_centavos": total_cent,
            "total_transacoes": qtd_trx,
            "conciliadas_diretas_qtd": qtd_trx,
            "conciliadas_diretas_centavos": conc_cent,
            "conciliadas_diretas_percentual": 100.0 if total_cent else 0.0,
            "total_processos_unicos": sum(len(g.pagamentos) for g in grupos),
        }

    def listar_associacoes(self, analise_id: str) -> List[AssociacaoGrupo]:
        grupos = self._data.get(analise_id)
        if grupos is None:
            raise LookupError(f"Análise '{analise_id}' não encontrada no ambiente demonstrativo.")
        return deepcopy(grupos)


class DemoClassifierAdapter:
    """Implementação sintética de ClassifierPort ilustrando o Modelo B."""

    def __init__(self) -> None:
        self._resultados: Dict[tuple[str, int], ResultadoClassificacaoAnual] = {
            ("ana_demo_2025", 2025): self._build_demo_2025()
        }

    @staticmethod
    def _build_demo_2025() -> ResultadoClassificacaoAnual:
        lancs = [
            LancamentoClassificado(
                transacao_id="trx_demo_001",
                associacao_id="asc_demo_001",
                data="2025-03-10",
                valor_centavos=1250000,
                descricao="TED FORNECEDOR ALIMENTOS EXEMPLO LTDA",
                estado=EstadoClassificacao.CLASSIFICADO_REGRA_DOCUMENTAL,
                parcelas=[
                    ParcelaClassificacao(
                        pagamento_id="pag_demo_001",
                        processo="101",
                        acao_qdd="2.064",
                        fonte_recurso="1500",
                        valor_centavos=1250000,
                        bloco_qdd=BlocoAgilizaSUAS.MANUTENCAO_FMAS,
                        bloco_final=BlocoAgilizaSUAS.PROTECAO_BASICA,
                        categoria="Material de Consumo",
                        subcategoria="Gêneros de Alimentação",
                        estado=EstadoClassificacao.CLASSIFICADO_REGRA_DOCUMENTAL,
                        metodo="historico_sobre_qdd_demo",
                        evidencias=[
                            EvidenciaDocumental(
                                documento_id="doc_demo_rel_03",
                                pagina=1,
                                campo="historico",
                                trecho="Aquisição de gêneros alimentícios para atendimento ao CRAS Sede.",
                            )
                        ],
                    )
                ],
            ),
            LancamentoClassificado(
                transacao_id="trx_demo_002",
                associacao_id="asc_demo_002",
                data="2025-03-15",
                valor_centavos=320000,
                descricao="DEB CONCESSIONARIA AGUA EXEMPLO",
                estado=EstadoClassificacao.COMPARTILHADO_MANUTENCAO,
                parcelas=[
                    ParcelaClassificacao(
                        pagamento_id="pag_demo_002",
                        processo="202",
                        acao_qdd="2.064",
                        fonte_recurso="1500",
                        valor_centavos=320000,
                        bloco_qdd=BlocoAgilizaSUAS.MANUTENCAO_FMAS,
                        bloco_final=BlocoAgilizaSUAS.MANUTENCAO_FMAS,
                        categoria="Locações e Concessionárias",
                        subcategoria="Conta de Água e Esgoto",
                        estado=EstadoClassificacao.COMPARTILHADO_MANUTENCAO,
                        metodo="isolamento_compartilhadas_demo",
                        alvos_compartilhados=[
                            BlocoAgilizaSUAS.PROTECAO_BASICA,
                            BlocoAgilizaSUAS.PROTECAO_ESPECIAL,
                        ],
                        evidencias=[
                            EvidenciaDocumental(
                                documento_id="doc_demo_rel_03",
                                pagina=2,
                                campo="historico",
                                trecho="Fornecimento de água potável para sede do CRAS e sede do CREAS.",
                            )
                        ],
                    )
                ],
            ),
        ]
        return DemoClassifierAdapter._recompute_summary(
            analise_id="ana_demo_2025",
            municipio="Município Exemplo - BA",
            conta_corrente="00.000-0 (Fonte 1500)",
            ano=2025,
            metodologia=MetodologiaClassificacao.MODELO_B_HISTORICO_SOBRE_QDD,
            lancs=lancs,
        )

    @staticmethod
    def _recompute_summary(
        analise_id: str,
        municipio: str,
        conta_corrente: str,
        ano: int,
        metodologia: MetodologiaClassificacao,
        lancs: List[LancamentoClassificado],
    ) -> ResultadoClassificacaoAnual:
        qdd_map: Dict[BlocoAgilizaSUAS, int] = {}
        modb_map: Dict[BlocoAgilizaSUAS, int] = {}
        total = 0
        for l in lancs:
            for p in l.parcelas:
                total += p.valor_centavos
                qdd_map[p.bloco_qdd] = qdd_map.get(p.bloco_qdd, 0) + p.valor_centavos
                alvo = p.bloco_qdd if metodologia == MetodologiaClassificacao.MODELO_A_QDD else p.bloco_final
                modb_map[alvo] = modb_map.get(alvo, 0) + p.valor_centavos
        all_blks = sorted(set(qdd_map) | set(modb_map), key=lambda b: -modb_map.get(b, 0))
        blocos = []
        for b in all_blks:
            vq = qdd_map.get(b, 0)
            vb = modb_map.get(b, 0)
            pct = round((vb / total * 100.0), 2) if total else 0.0
            blocos.append(
                ResumoBlocoAgilizaSUAS(
                    bloco=b,
                    valor_qdd_centavos=vq,
                    valor_modelo_b_centavos=vb,
                    diferenca_centavos=vb - vq,
                    percentual_exercicio=pct,
                )
            )
        return ResultadoClassificacaoAnual(
            analise_id=analise_id,
            municipio=municipio,
            conta_corrente=conta_corrente,
            ano=ano,
            metodologia=metodologia,
            total_despesas_centavos=total,
            blocos=blocos,
            lancamentos=lancs,
        )

    def executar_classificacao(
        self, analise_id: str, pedido: PedidoExecucaoClassificacao
    ) -> ResultadoClassificacaoAnual:
        base = self._resultados.get((analise_id, pedido.ano))
        if base is None:
            raise LookupError(f"Base demonstrativa não encontrada para {analise_id}/{pedido.ano}.")
        res = self._recompute_summary(
            analise_id=base.analise_id,
            municipio=base.municipio,
            conta_corrente=base.conta_corrente,
            ano=base.ano,
            metodologia=pedido.metodologia,
            lancs=deepcopy(base.lancamentos),
        )
        self._resultados[(analise_id, pedido.ano)] = res
        return deepcopy(res)

    def obter_classificacao(self, analise_id: str, ano: int) -> ResultadoClassificacaoAnual:
        res = self._resultados.get((analise_id, ano))
        if res is None:
            raise LookupError(f"Classificação não encontrada para {analise_id}/{ano}.")
        return deepcopy(res)

    def registrar_revisao(
        self, analise_id: str, ano: int, revisao: PedidoRevisaoClassificacao
    ) -> ResultadoClassificacaoAnual:
        res = self._resultados.get((analise_id, ano))
        if res is None:
            raise LookupError(f"Classificação não encontrada para {analise_id}/{ano}.")
        alvo = next((l for l in res.lancamentos if l.transacao_id == revisao.transacao_id), None)
        if alvo is None:
            raise LookupError(f"Transação '{revisao.transacao_id}' não encontrada.")
        soma_revisao = sum(p.valor_centavos for p in revisao.parcelas)
        if soma_revisao != alvo.valor_centavos:
            raise ValueError(
                f"Soma das parcelas ({soma_revisao}) diverge do valor da transação ({alvo.valor_centavos})."
            )
        alvo.estado = EstadoClassificacao.CLASSIFICADO_REVISAO_HUMANA
        alvo.motivo = revisao.justificativa
        alvo.parcelas = [
            ParcelaClassificacao(
                pagamento_id=p.pagamento_id,
                valor_centavos=p.valor_centavos,
                bloco_qdd=alvo.parcelas[0].bloco_qdd if alvo.parcelas else p.bloco_final,
                bloco_final=p.bloco_final,
                categoria=p.categoria,
                subcategoria=p.subcategoria,
                estado=EstadoClassificacao.CLASSIFICADO_REVISAO_HUMANA,
                metodo="revisao_humana_documentada",
                evidencias=[p.evidencia_natureza],
            )
            for p in revisao.parcelas
        ]
        updated = self._recompute_summary(
            analise_id=res.analise_id,
            municipio=res.municipio,
            conta_corrente=res.conta_corrente,
            ano=res.ano,
            metodologia=res.metodologia,
            lancs=res.lancamentos,
        )
        self._resultados[(analise_id, ano)] = updated
        return deepcopy(updated)
