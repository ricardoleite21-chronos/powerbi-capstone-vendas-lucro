![Vendas e Lucro no Power BI](docs/assets/banner.svg)

[![Power BI PBIP](docs/assets/badge-pbi.svg)](powerbi/VendasELucro.pbip)
[![Fonte Financial Sample](docs/assets/badge-data.svg)](https://learn.microsoft.com/pt-br/power-bi/create-reports/sample-financial-download)
[![80 recortes conferidos](docs/assets/badge-qa.svg)](docs/evidencias/mes-mercado.csv)
[![RLS com três perfis](docs/assets/badge-rls.svg)](docs/seguranca-rls.md)
[![Prévia HTML offline](docs/assets/badge-preview.svg)](preview/index.html)
[![Formação Microsoft](docs/assets/badge-cert.svg)](https://www.coursera.org/account/accomplishments/specialization/517O1QRDCVWL)

# Vendas e Lucro no Power BI

**Versão 2.0 · aplicação prática dos oito módulos da formação.** [Confira a matriz módulo → entrega → evidência.](docs/alinhamento.md) O ZIP privado inclui o [PDF oficial do certificado](certificado/README.md).

**Em quais mercados vender mais não significou melhorar a margem?** Este estudo reproduz o roteiro comercial do [capstone Microsoft Power BI Data Analyst, via Coursera](https://www.coursera.org/learn/deploy-and-maintain-power-bi-assets-and-capstone-project): preparar o Excel, modelar em Power BI, calcular medidas DAX, construir relatórios de vendas e lucro e consolidar a leitura executiva.

**Base alternativa:** amostra pública **Financial Sample**, da Microsoft, com 700 linhas. Não é o Excel original da atividade. A prévia usa agregados calculados dessa base de exemplo, não dados de empresa real nem dados da YDUQS.

![Prévia dos resultados: todos os mercados cresceram em vendas; Canadá e Alemanha perderam margem.](docs/assets/painel-executivo.svg)

*Imagem da prévia offline calculada a partir do Excel, não captura do Power BI Desktop.*

## O que os dados mostram

Comparação entre **setembro a dezembro de 2013 e o mesmo intervalo de 2014**. A base não contém janeiro a agosto de 2013, então comparar totais anuais distorceria o crescimento.

- **Canadá:** vendas +55,86%, margem −0,88 ponto percentual. **Alemanha:** vendas +21,67%, margem −0,59 p.p. Ambos tiveram mais lucro em valor absoluto; o que caiu foi a margem.
- **Enterprise:** vendas +47,22%, mas o prejuízo passou de **193,76 mil** para **221,65 mil**. É o primeiro recorte que eu investigaria para entender quais produtos e descontos agravaram a perda absoluta. O painel sinaliza a prioridade, não a causa.
- No intervalo comparável, o total cresceu **36,88% em vendas**, e a margem passou de **14,68% para 15,03%**. A melhoria agregada esconde a queda de margem em dois mercados.

[Abra a prévia HTML](preview/index.html) no navegador depois de extrair os arquivos. Ela reúne o painel e as tabelas de referência de vendas e lucro.

## Abrir no Power BI Desktop

1. Extraia o projeto inteiro sem separar o arquivo `.pbip` das pastas vizinhas.
2. No Power BI Desktop atualizado para Windows, abra [`powerbi/VendasELucro.pbip`](powerbi/VendasELucro.pbip). Se a versão pedir, habilite o formato de projetos/relatório aprimorado (PBIP/PBIR).
3. Selecione **Atualizar**. A consulta usa a URL pública da Microsoft; escolha acesso **Anônimo** se for solicitado. O Excel original não foi copiado para o repositório. Se o download falhar, vá a **Transformar dados → Gerenciar parâmetros** e preencha `CaminhoExcel` com o caminho do Excel oficial local. Para usar a fonte Web novamente, deixe o parâmetro vazio.
4. Compare os números com [as consultas de conferência DAX](docs/Conferencia.dax) e [o roteiro de validação](docs/validacao-e-service.md). Se precisar de um `.pbix`, salve nesse formato **depois** de abrir e validar.

| Página | Pergunta respondida |
| --- | --- |
| Painel executivo | Quais mercados cresceram em vendas e perderam margem? |
| Relatório de vendas | Quanto foi vendido por mês, país e produto? |
| Relatório de lucro | Que produtos e segmentos geraram lucro ou prejuízo? |
| Auditoria de acesso | Sob a função aplicada, quais mercados e linhas estão visíveis? |

## Como o resultado foi conferido

O modelo usa uma tabela fato e quatro dimensões (**Tempo, Mercado, Produto e Segmento**). O cálculo de margem é **lucro total ÷ vendas líquidas totais**, não a média de margens por linha. O período completo reconcilia **118.726.350,26** em vendas líquidas e **16.893.702,26** em lucro nas unidades monetárias da base.

- **Feito:** 700 linhas reconciliadas com o Excel do exemplo; 80 combinações mês × mercado conferidas; 43 arquivos da definição do Power BI validados pelos esquemas públicos da Microsoft, com 33 visuais ligados ao modelo, textos alternativos e tabulação única por página.
- **RLS implementado:** Canadá, Alemanha e controle sem acesso. As regras do modelo foram conferidas e os resultados esperados simulados offline. [Veja o teste de acesso positivo e negativo.](docs/seguranca-rls.md)
- **Não verificado neste ambiente:** abertura, atualização, DAX, acessibilidade renderizada e RLS no motor Power BI Desktop. O arquivo entregue é **PBIP editável**, não PBIX.
- **Não publicado:** painel fixado, alertas e assinaturas no Power BI Service estão no [roteiro de validação](docs/validacao-e-service.md), não apresentados como executados.

## Reproduzir a conferência

```bash
python -m pip install -r requirements.txt
python scripts/audit.py "caminho/Financial Sample.xlsx"
python scripts/check_bindings.py
```

A auditoria mantém quatro casas monetárias antes de agregar, para não acumular diferenças de arredondamento, e só arredonda a apresentação. [Medidas DAX](docs/Medidas.dax) · [Consulta Power Query](docs/FonteFinanceira.m) · [Acessibilidade](docs/acessibilidade.md) · [Laboratório autoral PL-300](docs/pratica-pl300.md)
