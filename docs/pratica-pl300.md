# Laboratório original | preparação prática para PL-300

Atividades autorais alinhadas ao [guia oficial de estudo PL-300](https://learn.microsoft.com/pt-br/credentials/certifications/resources/study-guides/pl-300). Não são questões do exame, não reproduzem o simulado oficial nem equivalem à certificação Microsoft.

## Desafios e evidências de aceite

| Área | Exercício na mesma base comercial | Resultado esperado |
|---|---|---|
| Preparar | Trocar o parâmetro `CaminhoExcel` entre a fonte pública e uma cópia local do mesmo Excel; atualizar e conferir tipos e chaves. | Mesmas 700 linhas e mesmos totais. Um arquivo de teste com chave em branco deve falhar com erro de qualidade, sem substituir por zeros. |
| Modelar | Conferir estrela e direção dos filtros. Calcular lucro, margem ponderada e crescimento no mesmo intervalo dos dois anos. | Margem total ≈ 14,2291%; crescimento set.–dez. ≈ 36,88%; lucro coincide com a coluna original reconciliada. |
| Visualizar e analisar | Isolar Canadá e Alemanha. Explicar por que aumentar vendas não garante melhorar margem; identificar o caso distinto de Enterprise. | Canadá +55,86% em vendas e −0,88 p.p. em margem; Alemanha +21,67% e −0,59 p.p.; Enterprise teve maior prejuízo absoluto. |
| Gerenciar e proteger | Simular os três perfis, observar o controle sem função, publicar apenas em workspace de teste autorizado e validar como Visualizador. | 140 / 140 / 0 linhas nos três perfis; controle de 700. Alertas e assinatura só contam após evidência no Service. |

## Autoavaliação

- **0:** não consigo demonstrar a tarefa.
- **1:** a execução funciona, mas o resultado não foi comparado a uma referência.
- **2:** a execução e o resultado estão registrados com evidência.

O objetivo de estudo é **2 em todas as áreas**. Isso é uma escala de laboratório, não pontuação oficial. Use [o checklist de implantação](validacao-e-service.md) e [o registro de validação](evidencias/validacao.json).
