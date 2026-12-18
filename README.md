# Collega Contracts API — Conciliação Bancária & Classificação AgilizaSUAS

Camada pública de **contratos de domínio, interfaces hexagonais (Ports) e API REST FastAPI** para conciliação bancária municipal e classificação anual de despesas do **FMAS (Fundo Municipal de Assistência Social)** no padrão **AgilizaSUAS**.

> **Segurança e Propriedade Intelectual:** Este repositório contém exclusivamente os contratos tipados, DTOs HTTP, invariantes contábeis, documentação conceitual e um adaptador demonstrativo com dados **100% sintéticos/anonimizados**. Todo motor proprietário de heurísticas, prompts de IA, raspagem/integração e-TCM e bases reais de municípios permanece isolado em pacote privado.

---

## Arquitetura (Ports & Adapters)

```text
┌───────────────────────────────────────────────────────────────────┐
│                 REPOSITÓRIO PÚBLICO (este projeto)                │
│                                                                   │
│  src/api/          ──▶  FastAPI (REST + OpenAPI + DTOs)           │
│  src/contracts/    ──▶  Modelos Pydantic + Protocols (Ports)      │
│  src/adapters/     ──▶  DemoStub (dados sintéticos para testes)   │
└───────────────────────────────▲───────────────────────────────────┘
                                │ implementa Protocol (Port)
┌───────────────────────────────┴───────────────────────────────────┐
│              PACOTE PRIVADO (fora deste repositório)              │
│                                                                   │
│  collega-intelligence ──▶ ReconcilerPort, ClassifierPort,         │
│                           prompts IA, heurísticas Modelo B, e-TCM │
└───────────────────────────────────────────────────────────────────┘
```

---

## Estrutura do Projeto

```text
collega-contracts-api/
├── README.md
├── pyproject.toml
├── run_api.py
├── docs/
│   ├── CONCEITO_E_CONTEXTO.md     # Contexto FMAS/SUAS, Modelo A vs Modelo B, Compartilhadas
│   ├── CONTRATOS_E_FLUXO.md       # Contratos Pydantic, invariantes e rotas REST
│   └── INTEGRACAO_PRIVADA.md      # Como plugar o motor privado via ServiceContainer
├── src/
│   ├── contracts/
│   │   ├── domain.py              # TransacaoBancaria, Pagamento, AssociacaoGrupo
│   │   ├── classification.py      # BlocoAgilizaSUAS, ResultadoClassificacaoAnual, Revisão
│   │   └── ports.py               # StatementParserPort, ReconcilerPort, ClassifierPort
│   ├── adapters/
│   │   └── demo_provider.py       # Adaptador demonstrativo com dados fictícios
│   └── api/
│       ├── app.py                 # create_app(ServiceContainer)
│       ├── schemas.py             # DTOs HTTP
│       ├── routes_reconcile.py    # /api/v1/analises/{id}/resumo e /transacoes
│       └── routes_classification.py # /api/v1/.../classificacao-anual e /revisoes
└── tests/
    └── test_contracts_api.py      # Testes unitários e de contrato HTTP
```

---

## Como Executar Localmente

```bash
# 1. Instalar dependências
pip install -e ".[dev]"

# 2. Rodar os testes de contrato
pytest -v

# 3. Subir o servidor OpenAPI / Swagger
python run_api.py
# Documentação interativa disponível em: http://127.0.0.1:8010/docs
```

---

## Documentação Detalhada

- [Conceito e Contexto Contábil (FMAS / AgilizaSUAS / Modelo B)](docs/CONCEITO_E_CONTEXTO.md)
- [Contratos de Domínio, Invariantes e Rotas REST](docs/CONTRATOS_E_FLUXO.md)
- [Guia de Integração com o Motor Privado](docs/INTEGRACAO_PRIVADA.md)
