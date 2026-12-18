# Contratos de Domínio, Invariantes e Fluxo da API

## 1. Invariantes Contábeis Garantidas pelos Contratos

1. **Fechamento 100% (`ResultadoClassificacaoAnual.fechamento_consistente()`):**
   A soma de `valor_modelo_b_centavos` de todos os blocos deve ser rigorosamente igual a `total_despesas_centavos`.
2. **Precisão em Centavos (`int`):**
   Todos os valores monetários trafegam em inteiros (`valor_centavos`) para eliminar erros de ponto flutuante.
3. **Particionamento Exato na Revisão Manual:**
   Ao revisar um lançamento (`PedidoRevisaoClassificacao`), a soma das `parcelas` informadas deve igualar exatamente `valor_centavos` da transação original; caso contrário, a API retorna `409 Conflict`.
4. **Rastreabilidade Documental Obrigatória (`EvidenciaDocumental`):**
   Toda revisão humana exige `documento_id`, `pagina >= 1` e `trecho` com pelo menos `12` caracteres significativos (`422 Unprocessable Entity` se violado).

---

## 2. Endpoints Disponíveis

### Sistema
| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/health` | Verifica status da API e se há motor privado acoplado (`private_intelligence_attached`). |

### Conciliação Bancária (`/api/v1`)
| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/api/v1/analises/{analise_id}/resumo` | Retorna KPIs consolidados da conciliação (`StatusConciliacaoResumo`). |
| `GET` | `/api/v1/analises/{analise_id}/transacoes` | Lista transações conciliadas ou pendentes (`?resultado=CONCILIADO`). |

### Classificação Anual AgilizaSUAS (`/api/v1`)
| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/api/v1/classificacao-anual/blocos` | Retorna a lista oficial de blocos (`BlocoAgilizaSUAS`). |
| `POST` | `/api/v1/analises/{analise_id}/classificacao-anual` | Executa o fechamento anual conforme `MetodologiaClassificacao` (Modelo A ou B). |
| `GET` | `/api/v1/analises/{analise_id}/classificacao-anual/{ano}` | Consulta o fechamento anual consolidado e todas as parcelas. |
| `POST` | `/api/v1/analises/{analise_id}/classificacao-anual/{ano}/revisoes` | Registra revisão humana documentada preservando o fechamento 100%. |
