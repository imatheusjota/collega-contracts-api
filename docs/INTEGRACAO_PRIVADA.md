# Guia de Integração com o Motor Privado

Esta API foi desenhada no padrão **Ports & Adapters (Arquitetura Hexagonal)** para permitir que o repositório público exponha os contratos e endpoints sem revelar regras proprietárias, prompts de IA ou dados municipais reais.

## 1. Implementando os Ports no Pacote Privado

No seu pacote privado (ex.: `collega-intelligence`), implemente os protocolos definidos em `src/contracts/ports.py`:

- `ReconcilerPort`: `obter_resumo(analise_id)` e `listar_associacoes(analise_id)`
- `ClassifierPort`: `executar_classificacao(analise_id, pedido)`, `obter_classificacao(analise_id, ano)` e `registrar_revisao(analise_id, ano, revisao)`
- `StatementParserPort`: `parse_extrato(caminho_pdf)` e `parse_relacao_pagamentos(caminho_pdf)`

## 2. Injeção em Produção (`create_app`)

```python
from src.api.app import ServiceContainer, create_app
from collega_intelligence.adapters import PrivateReconciler, PrivateClassifier

container = ServiceContainer(
    reconciler=PrivateReconciler(db_path="data/collega.db"),
    classifier=PrivateClassifier(db_path="data/collega.db"),
    engine_mode="production_private",
    private_intelligence_attached=True,
)

app = create_app(container)
```

Dessa forma, `GET /health` passa a reportar `private_intelligence_attached: true` mantendo **100% de compatibilidade** com clientes, frontends e pipelines que consomem os contratos públicos.
