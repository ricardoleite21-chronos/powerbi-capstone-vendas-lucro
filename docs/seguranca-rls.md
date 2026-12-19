# Segurança por mercado | laboratório RLS

As funções já estão no modelo semântico. A regra reside em `Mercado[Pais]` e a dimensão filtra a fato pela relação ativa um-para-muitos. O parâmetro de fonte e os relatórios não guardam credenciais nem usuários reais.

| Função estática | Expressão na dimensão Mercado | Linhas de fato esperadas | Mercados esperados |
|---|---|---:|---:|
| Mercado_Canada | `Mercado[Pais] = "Canada"` | 140 | 1 |
| Mercado_Alemanha | `Mercado[Pais] = "Germany"` | 140 | 1 |
| Sem_Acesso | `FALSE()` | 0 | 0 |
| Controle sem aplicar função | Não é uma função | 700 | 5 |

## Teste positivo e negativo

1. Atualize o arquivo e abra **Auditoria de acesso**. Sem simular função, espere 5 mercados e 700 linhas.
2. Em **Modelagem → Exibir como**, selecione apenas `Mercado_Canada`. A auditoria deve mostrar **Canadá**, 140 linhas e aproximadamente **24.887.654,89** em vendas (valor da fonte, antes da exibição, 24.887.654,8850). Alemanha e os demais mercados não devem aparecer.
3. Repita com `Mercado_Alemanha`: **Alemanha**, 140 linhas e **23.505.340,82** em vendas; Canadá não deve aparecer.
4. Em **Sem_Acesso**, espere **zero linhas e mercados**, sem barras ou registros do relatório. Medidas monetárias DAX podem retornar em branco; zeros no CSV são convenção do teste independente.
5. Abra **Vendas** e **Lucro** sob a função e teste filtros e drill de comparação. Em **Painel executivo**, confirme que as medidas de setembro a dezembro preservam o mercado permitido mesmo quando redefinem o filtro de tempo.
6. No Service, quando autorizado, teste como um usuário **Visualizador** associado à função apropriada. RLS não restringe administradores, membros ou colaboradores do workspace. Funções combinadas são **aditivas**: `Sem_Acesso` não anula outra função que concede acesso. Não combine perfis sem política explícita.

[Resultados esperados calculados offline](evidencias/rls-oraculo.csv) · [Guia oficial de RLS](https://learn.microsoft.com/pt-br/power-bi/enterprise/service-admin-rls)

**Prova existente:** regras e relacionamento verificados na definição do modelo, e recortes testados em Python sobre o Excel da Microsoft. **Prova ainda necessária:** teste de autorização no motor Power BI Desktop e teste com Visualizador no Service. Não trate o teste Python como verificação de segurança em produção. O HTML é uma prévia pública da base de exemplo, não uma interface protegida por RLS.
