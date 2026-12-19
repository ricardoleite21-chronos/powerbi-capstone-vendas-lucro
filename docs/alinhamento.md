# Matriz de evidências | oito módulos

Mesmo caso comercial em toda a trilha. Esta é uma **aplicação prática dos oito módulos**, não uma cópia das videoaulas, do workbook do exercício, do simulado oficial ou de cada tópico da plataforma. Base pública alternativa: Financial Sample da Microsoft.

| Módulo | Aplicação no capstone | Evidência e estado |
| --- | --- | --- |
| 1. Preparar dados no Excel | Examinar a tabela financeira, campos e granularidade; reconciliar vendas, custo, descontos e lucro. | [Auditoria do Excel](../scripts/audit.py) e [totais](evidencias/total.csv): conferidos offline. |
| 2. Fundamentos de Power BI | Organizar o caso em vendas, rentabilidade e perguntas para a coordenação comercial. | [Prévia dos relatórios](../preview/index.html): gerada; PBIR correspondente no projeto. |
| 3. Extrair, transformar e carregar | Parâmetro para fonte Web ou Excel local, normalização, tipagem, bloqueio de linhas sem chave. | [Consulta M](FonteFinanceira.m): implementada; atualização M no Desktop pendente. |
| 4. Modelar dados | Modelo estrela, quatro dimensões, filtros unidirecionais e medidas DAX de comparação justa. | [Modelo editável](../powerbi/VendasELucro.SemanticModel/model.bim), [medidas](Medidas.dax) e [consultas de conferência](Conferencia.dax). Vínculos verificados offline; execução DAX pendente. |
| 5. Analisar e visualizar | Tendência mensal, vendas por mercado/produto, lucro por segmento e análise executiva. | [Painel de referência](assets/painel-executivo.svg) e [80 comparações](evidencias/mes-mercado.csv): números conferidos. |
| 6. Criar relatórios com design | Hierarquia visual, filtros, alt text, tabulação, tabelas com valores e prévia de alto contraste. | [Checklist de acessibilidade](acessibilidade.md) e [teste de estrutura](../scripts/check_bindings.py): 33 visuais conferidos nos arquivos; navegação/leitor de tela no Desktop pendentes. |
| 7. Publicar, manter e executar o capstone | Dois relatórios, painel executivo, página de auditoria e três funções estáticas de RLS. Preparar publicação, refresh, alerta e assinatura. | [Regras e checklist RLS](seguranca-rls.md), [referência de resultados](evidencias/rls-oraculo.csv) e [roteiro do Service](validacao-e-service.md). RLS reproduzido em Python; envio/publicação/teste com Visualizador não executados. |
| 8. Preparar o PL-300 | Desafios de preparação, modelagem, análise e segurança no próprio projeto. | [Laboratório autoral com critérios de aceite](pratica-pl300.md). Não é simulado oficial nem aprovação no exame. |

**Critério de conclusão técnica:** abrir e atualizar o PBIP, comparar com as evidências, passar pelos testes de acessibilidade e RLS no Desktop e, no workspace autorizado, confirmar atualização, visibilidade, alerta e assinatura. Não confundir roteiro documentado com evidência de execução.
