"""Testes de contrato e integração da API pública Collega Contracts."""

from fastapi.testclient import TestClient
from src.adapters import DemoClassifierAdapter, DemoReconcilerAdapter
from src.api.app import ServiceContainer, create_app
from src.contracts import BlocoAgilizaSUAS, ClassifierPort, ReconcilerPort


def _client() -> TestClient:
    container = ServiceContainer(
        reconciler=DemoReconcilerAdapter(),
        classifier=DemoClassifierAdapter(),
    )
    return TestClient(create_app(container))


def test_ports_protocols_satisfied() -> None:
    assert isinstance(DemoReconcilerAdapter(), ReconcilerPort)
    assert isinstance(DemoClassifierAdapter(), ClassifierPort)


def test_healthcheck() -> None:
    client = _client()
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["private_intelligence_attached"] is False


def test_reconcile_summary_and_transactions() -> None:
    client = _client()
    resumo = client.get("/api/v1/analises/ana_demo_2025/resumo")
    assert resumo.status_code == 200
    assert resumo.json()["total_debitos_centavos"] == 1570000

    trxs = client.get("/api/v1/analises/ana_demo_2025/transacoes")
    assert trxs.status_code == 200
    assert trxs.json()["total"] == 2


def test_classification_modelo_b_vs_modelo_a_and_invariant() -> None:
    client = _client()
    # Modelo B (Histórico > QDD + Isolamento de Compartilhadas)
    resp_b = client.post(
        "/api/v1/analises/ana_demo_2025/classificacao-anual",
        json={"ano": 2025, "metodologia": "MODELO_B_HISTORICO_SOBRE_QDD", "usar_ia": False},
    )
    assert resp_b.status_code == 200
    data_b = resp_b.json()
    assert data_b["total_despesas_centavos"] == 1570000
    blocos_b = {b["bloco"]: b["valor_modelo_b_centavos"] for b in data_b["blocos"]}
    assert blocos_b[BlocoAgilizaSUAS.PROTECAO_BASICA.value] == 1250000
    assert blocos_b[BlocoAgilizaSUAS.MANUTENCAO_FMAS.value] == 320000

    # Modelo A (QDD puro)
    resp_a = client.post(
        "/api/v1/analises/ana_demo_2025/classificacao-anual",
        json={"ano": 2025, "metodologia": "MODELO_A_QDD", "usar_ia": False},
    )
    assert resp_a.status_code == 200
    blocos_a = {b["bloco"]: b["valor_modelo_b_centavos"] for b in resp_a.json()["blocos"]}
    assert blocos_a[BlocoAgilizaSUAS.MANUTENCAO_FMAS.value] == 1570000


def test_manual_review_requires_valid_evidence_and_preserves_total() -> None:
    client = _client()
    # Rejeita evidência curta (<12 chars)
    bad = client.post(
        "/api/v1/analises/ana_demo_2025/classificacao-anual/2025/revisoes",
        json={
            "pedido_id": "rev_demo_001",
            "transacao_id": "trx_demo_001",
            "justificativa": "Ajuste conforme documento oficial.",
            "parcelas": [
                {
                    "pagamento_id": "pag_demo_001",
                    "valor_centavos": 1250000,
                    "bloco_final": BlocoAgilizaSUAS.PROTECAO_ESPECIAL.value,
                    "categoria": "Material de Consumo",
                    "subcategoria": "Gêneros de Alimentação",
                    "evidencia_natureza": {
                        "documento_id": "doc_1",
                        "pagina": 1,
                        "campo": "historico",
                        "trecho": "curto",
                    },
                }
            ],
        },
    )
    assert bad.status_code == 422

    # Aceita revisão válida mantendo fechamento 100%
    ok = client.post(
        "/api/v1/analises/ana_demo_2025/classificacao-anual/2025/revisoes",
        json={
            "pedido_id": "rev_demo_002",
            "transacao_id": "trx_demo_001",
            "justificativa": "Comprovado atendimento exclusivo ao CREAS no processo.",
            "parcelas": [
                {
                    "pagamento_id": "pag_demo_001",
                    "valor_centavos": 1250000,
                    "bloco_final": BlocoAgilizaSUAS.PROTECAO_ESPECIAL.value,
                    "categoria": "Material de Consumo",
                    "subcategoria": "Gêneros de Alimentação",
                    "evidencia_natureza": {
                        "documento_id": "doc_demo_rel_03",
                        "pagina": 1,
                        "campo": "historico",
                        "trecho": "Aquisição de gêneros alimentícios para atendimento ao CREAS.",
                    },
                }
            ],
        },
    )
    assert ok.status_code == 200
    assert ok.json()["total_despesas_centavos"] == 1570000
