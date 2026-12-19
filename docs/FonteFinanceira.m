let
    Arquivo = if Text.Trim(CaminhoExcel) = "" then
        Web.Contents("https://download.microsoft.com", [RelativePath = "download/1/4/E/14EDED28-6C58-4055-A65C-23B4DA81C4DE/Financial%20Sample.xlsx"])
        else File.Contents(CaminhoExcel),
    Excel = Excel.Workbook(Arquivo, null, true),
    Dados = Excel{[Item="financials", Kind="Table"]}[Data],
    Limpos = Table.TransformColumnNames(Dados, each Text.Trim(_)),
    Traduzidos = Table.RenameColumns(Limpos, {{"Segment", "Segmento"}, {"Country", "Pais"}, {"Product", "Produto"}, {"Discount Band", "FaixaDesconto"}, {"Units Sold", "Unidades"}, {"Gross Sales", "VendaBruta"}, {"Discounts", "Descontos"}, {"Sales", "VendaLiquida"}, {"COGS", "Custo"}, {"Profit", "LucroOrigem"}, {"Date", "Data"}}),
    Colunas = Table.SelectColumns(Traduzidos, {"Segmento", "Pais", "Produto", "FaixaDesconto", "Unidades", "VendaBruta", "Descontos", "VendaLiquida", "Custo", "LucroOrigem", "Data"}),
    Textos = Table.TransformColumns(Colunas, {{"Pais", Text.Trim, type text}, {"Produto", Text.Trim, type text}, {"Segmento", Text.Trim, type text}, {"FaixaDesconto", Text.Trim, type text}}),
    Tipos = Table.TransformColumnTypes(Textos, {{"Segmento", type text}, {"Pais", type text}, {"Produto", type text}, {"FaixaDesconto", type text}, {"Unidades", type number}, {"VendaBruta", Currency.Type}, {"Descontos", Currency.Type}, {"VendaLiquida", Currency.Type}, {"Custo", Currency.Type}, {"LucroOrigem", Currency.Type}, {"Data", type date}}, "en-US"),
    SemChave = Table.SelectRows(Tipos, each [Data] = null or [Pais] = null or [Pais] = "" or [Produto] = null or [Produto] = "" or [Segmento] = null or [Segmento] = ""),
    Resultado = if Table.RowCount(SemChave) > 0 then error "Há linhas sem país, produto, segmento ou data." else Tipos
in
    Resultado
