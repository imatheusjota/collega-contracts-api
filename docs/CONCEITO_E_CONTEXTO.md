# Conceito e Contexto — Conciliação Bancária e Modelo B (AgilizaSUAS)

## 1. O Problema Real na Prestação de Contas do FMAS

Na gestão municipal da Assistência Social, os recursos próprios (**Fonte 1500**) movimentados na conta específica do **Fundo Municipal de Assistência Social (FMAS)** precisam ser demonstrados nos relatórios do **AgilizaSUAS** divididos por blocos programáticos:

- **Manutenção e Gestão do FMAS**
- **Proteção Social Básica** *(CRAS, SCFV, PAIF)*
- **Proteção Social Especial** *(CREAS, PAEFI, Acolhimento Institucional)*
- **Benefícios Eventuais** *(Auxílio Natalidade, Funeral, Aluguel Social, Cestas Básicas)*
- **Conselho Tutelar** *(quando vinculado à unidade orçamentária)*
- **Bolsa Família e CadÚnico** *(IGD-PBF)*
- **Manutenção das Ações do Grupo Programas** / **Defesa Civil**

Na prática contábil municipal, ocorrem três distorções recorrentes quando se analisa apenas o **QDD (Quadro de Detalhamento da Despesa)**:

1. **Concentração em Ação Genérica:** grande parte das despesas exclusivas de CRAS, SCFV, CREAS ou Acolhimento é empenhada na ação genérica de *Manutenção do FMAS*, inflando artificialmente a gestão e subestimando as proteções básica e especial.
2. **Inversão de Ação Orçamentária:** ocorre também o empenho de folha ou custeio de uma proteção na ação de outra (ex.: folha do SCFV empenhada na ação de Proteção Social Especial).
3. **Despesas Ausentes no Filtro Orçamentário Simples:** relatórios listados apenas por despesa empenhada no exercício deixam de fora **Restos a Pagar** pagos na conta bancária no ano e **guias separadas de encargos/impostos** (INSS, IRRF, ISS), além de eventualmente misturarem a **Fonte 1501** com a **Fonte 1500**.

---

## 2. Modelo A (QDD) vs. Modelo B (Histórico > QDD)

Esta arquitetura formaliza duas metodologias explícitas no contrato `MetodologiaClassificacao`:

| Metodologia | Regra Central | Uso Recomendado |
|---|---|---|
| **Modelo A (`MODELO_A_QDD`)** | Respeita estritamente o código da ação orçamentária do QDD. | Comparativo oficial com o balancete contábil. |
| **Modelo B (`MODELO_B_HISTORICO_SOBRE_QDD`)** | Parte do **100% das saídas reais do extrato bancário**; aplica o QDD como base inicial, mas **o Histórico documental prevalece sobre o QDD** quando identifica exclusivamente uma proteção/unidade. | Fechamento real da execução física/financeira para o AgilizaSUAS e Conselhos (CMAS). |

---

## 3. Regra de Ouro: Isolamento de Despesas Compartilhadas

Quando um mesmo documento de pagamento (por exemplo, fatura de água, energia elétrica ou serviço contínuo) cita **mais de uma proteção no histórico** (ex.: *"atendimento ao CRAS e ao CREAS"*):

- **Erro comum:** somar o valor integral nos dois blocos (dupla contagem) ou ratear arbitrariamente sem critério legal.
- **Regra do Modelo B (`COMPARTILHADO_MANUTENCAO`):** a despesa é **isolada em Manutenção e Gestão do FMAS**, preservando os alvos citados no campo `alvos_compartilhados` para total transparência. Assim, **nenhum centavo é contado duas vezes** e a soma de todos os blocos fecha exatamente **100% do extrato bancário (`Δ = R$ 0,00`)**.
