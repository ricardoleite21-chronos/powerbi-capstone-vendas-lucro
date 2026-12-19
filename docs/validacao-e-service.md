# Testes no Desktop e implantação no Service

Os números abaixo foram verificados por uma implementação independente que lê a amostra oficial. Isso não substitui executar DAX no Power BI. A base é didática, histórica e estática.

## Aceite no Desktop (a executar)

- [ ] Abrir o PBIP e atualizar o modelo; conferir 700 linhas, 5 países, 6 produtos e 5 segmentos.
- [ ] Rodar `Conferencia.dax`. Esperados: vendas **118.726.350,26**, custo **101.832.648,00**, lucro **16.893.702,26**, diferença contra o lucro do Excel **0,00** e margem **14,2291%**.
- [ ] Comparar após filtrar mês e país com [a referência de 80 recortes](evidencias/mes-mercado.csv). Em medidas de percentual, converter o decimal do DAX a percentagem. Tolerância: 0,01 monetária e 0,01 ponto percentual.
- [ ] Verificar que Canadá e Alemanha têm crescimento e variação negativa de margem na página executiva. As medidas de comparação ignoram filtros de Tempo de propósito, mas respeitam Mercado, Produto e Segmento.
- [ ] Testar filtros de ano, mercado e segmento nos relatórios de vendas e lucro; conferir rótulos e títulos; capturar as três páginas antes da publicação do portfólio.

- [ ] Executar [testes positivos e negativos de RLS](seguranca-rls.md) e [validação de acessibilidade](acessibilidade.md).

## Power BI Service (a executar em workspace autorizado)

1. Publicar em um workspace de teste, confirmar credenciais Anônimo da fonte pública e fazer uma atualização manual. Comparar totais com o Desktop.
2. Criar um dashboard no Service. Fixar cartões de **vendas, lucro e margem do período comparável**. Se o visual de cartão usado no relatório não permitir alertas após fixação, criar um cartão clássico elegível apenas para esta finalidade. A página executiva do PBIP não é o dashboard fixado do Service.
3. No bloco de margem comparável, criar um alerta de laboratório para valor abaixo de **14%**, sem configurar destinatários externos. Para testar a entrega, usar uma cópia de teste da fonte, produzir um valor acima e outro abaixo de 14% e atualizar o modelo entre os testes. Não alterar os números do Financial Sample no relatório principal. A amostra estática, por si só, não demonstra um disparo após atualização.
4. No modelo semântico, verificar os perfis RLS e validar com um Visualizador associado somente à função esperada. Registrar as exclusões confirmadas.
5. Ativar uma assinatura de teste para o próprio usuário e conferir a chegada. Licença, configurações do tenant e permissões do workspace determinam disponibilidade. Documentar atualização, valores de teste e resultado; não anunciar sucesso sem evidência.

Referências: [alertas em dashboards](https://learn.microsoft.com/en-us/power-bi/consumer/end-user-alerts) · [assinaturas por e-mail](https://learn.microsoft.com/en-us/power-bi/collaborate-share/end-user-subscribe).
