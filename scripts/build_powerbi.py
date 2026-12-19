"""Gera o projeto PBIP; Python 3.10+, sem dependências."""
from pathlib import Path
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parents[1]
PROJECT = 'VendasELucro'
DEST = ROOT / 'powerbi'
REPORT = DEST / (PROJECT + '.Report')
MODEL = DEST / (PROJECT + '.SemanticModel')
SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/'
BASE = 'item/report/definition/'
FILE = 'download/1/4/E/14EDED28-6C58-4055-A65C-23B4DA81C4DE/Financial Sample.xlsx'
SRC = 'https://download.microsoft.com/' + FILE.replace(' ', '%20')
MONEY='#,0.00;(#,0.00);0.00'
PCT='0.00%;-0.00%;0.00%'
def schema(path, version):
    return SCHEMA + f'{path}/{version}/schema.json'
def write(path, data, path_schema=None, version=None):
    if path_schema: data={'$schema':schema(path_schema,version), **data}
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ident(s): return sha256(s.encode()).hexdigest()[:20]

M_COLUMNS = [('Segment','Segmento','type text','string'),('Country','Pais','type text','string'),
 ('Product','Produto','type text','string'),('Discount Band','FaixaDesconto','type text','string'),
 ('Units Sold','Unidades','type number','double'),('Gross Sales','VendaBruta','Currency.Type','decimal'),
 ('Discounts','Descontos','Currency.Type','decimal'),('Sales','VendaLiquida','Currency.Type','decimal'),
 ('COGS','Custo','Currency.Type','decimal'),('Profit','LucroOrigem','Currency.Type','decimal'),
 ('Date','Data','type date','dateTime')]
def mlist(items): return '{' + ', '.join(items) + '}'
def q(s): return '"' + s + '"'
m_pairs=mlist(mlist([q(src),q(dst)]) for src,dst,*_ in M_COLUMNS)
m_types=mlist(mlist([q(dst),typ]) for _,dst,typ,_ in M_COLUMNS)
m_cols=mlist(q(dst) for _,dst,*_ in M_COLUMNS)
source=f'''let
    Arquivo = if Text.Trim(CaminhoExcel) = "" then
        Web.Contents("https://download.microsoft.com", [RelativePath = "{FILE.replace(' ', '%20')}"])
        else File.Contents(CaminhoExcel),
    Excel = Excel.Workbook(Arquivo, null, true),
    Dados = Excel{{[Item="financials", Kind="Table"]}}[Data],
    Limpos = Table.TransformColumnNames(Dados, each Text.Trim(_)),
    Traduzidos = Table.RenameColumns(Limpos, {m_pairs}),
    Colunas = Table.SelectColumns(Traduzidos, {m_cols}),
    Textos = Table.TransformColumns(Colunas, {{{{"Pais", Text.Trim, type text}}, {{"Produto", Text.Trim, type text}}, {{"Segmento", Text.Trim, type text}}, {{"FaixaDesconto", Text.Trim, type text}}}}),
    Tipos = Table.TransformColumnTypes(Textos, {m_types}, "en-US"),
    SemChave = Table.SelectRows(Tipos, each [Data] = null or [Pais] = null or [Pais] = "" or [Produto] = null or [Produto] = "" or [Segmento] = null or [Segmento] = ""),
    Resultado = if Table.RowCount(SemChave) > 0 then error "Há linhas sem país, produto, segmento ou data." else Tipos
in
    Resultado'''
calendar='''let
    Inicio = Date.StartOfYear(List.Min(FonteFinanceira[Data])),
    Fim = Date.EndOfYear(List.Max(FonteFinanceira[Data])),
    Datas = List.Dates(Inicio, Duration.Days(Fim-Inicio)+1, #duration(1,0,0,0)),
    Tabela = Table.FromList(Datas, Splitter.SplitByNothing(), {"Data"}),
    Tipos = Table.TransformColumnTypes(Tabela, {{"Data", type date}}),
    Ano = Table.AddColumn(Tipos, "Ano", each Date.Year([Data]), Int64.Type),
    Mes = Table.AddColumn(Ano, "Mes", each Date.Month([Data]), Int64.Type),
    Rotulo = Table.AddColumn(Mes, "AnoMes", each Date.ToText([Data], "yyyy-MM", "en-US"), type text)
in
    Rotulo'''
def col(name, dtype, hidden=False):
    o=dict(name=name,dataType=dtype,sourceColumn=name,summarizeBy='none')
    if dtype=='dateTime': o['formatString']='yyyy-MM-dd'
    if hidden: o['isHidden']=True
    return o
def table(name, cols, m, **kw):
    return dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=m.splitlines()))], **kw)
def ms(name,dax,fmt=None):
    o=dict(name=name,expression=dax)
    if fmt:o['formatString']=fmt
    return o
measures=[
 ms('Linhas visíveis','COALESCE(COUNTROWS(Fato), 0)','#,0'),
 ms('Mercados visíveis','COALESCE(DISTINCTCOUNT(Fato[Pais]), 0)','#,0'),
 ms('Vendas líquidas','SUM(Fato[VendaLiquida])',MONEY),
 ms('Vendas brutas','SUM(Fato[VendaBruta])',MONEY),
 ms('Descontos','SUM(Fato[Descontos])',MONEY),
 ms('Custo','SUM(Fato[Custo])',MONEY),
 ms('Lucro','[Vendas líquidas] - [Custo]',MONEY),
 ms('Lucro na fonte','SUM(Fato[LucroOrigem])',MONEY),
 ms('Margem','DIVIDE([Lucro], [Vendas líquidas])',PCT),
 ms('Unidades','SUM(Fato[Unidades])','#,0.0'),
 ms('Déficit de lucro','IF([Lucro] < 0, [Lucro], BLANK())',MONEY),
]
for ano in [2013,2014]:
    for n,b,f in [('Vendas','Vendas líquidas',MONEY),('Lucro','Lucro',MONEY),('Margem','Margem',PCT)]:
        measures.append(ms(f'{n} set-dez {ano}',f'CALCULATE([{b}], FILTER(ALL(Tempo), Tempo[Ano] = {ano} && Tempo[Mes] >= 9))',f))
measures.extend([ms('Crescimento vendas set-dez','DIVIDE([Vendas set-dez 2014] - [Vendas set-dez 2013], [Vendas set-dez 2013])',PCT),
 ms('Variação margem set-dez (pp)','IF(NOT ISBLANK([Margem set-dez 2013]) && NOT ISBLANK([Margem set-dez 2014]), 100 * ([Margem set-dez 2014] - [Margem set-dez 2013]))','0.00" pp";-0.00" pp";0.00" pp"')])
tabs=[table('Fato',[col(dst,typ,True) for _,dst,_,typ in M_COLUMNS],'FonteFinanceira',measures=measures),
 table('Tempo',[col('Data','dateTime',True),col('Ano','int64'),col('Mes','int64',True),col('AnoMes','string')],calendar)]
dims=[('Mercado','Pais'),('Produto','Produto'),('Segmento','Segmento')]
for plant,field in dims:
    tabs.append(table(plant,[col(field,'string')],f'Table.Sort(Table.Distinct(Table.SelectColumns(FonteFinanceira, {{"{field}"}})), {{{{"{field}", Order.Ascending}}}})'))
ROLE_FILTERS={
    'Mercado_Canada':'Mercado[Pais] = "Canada"',
    'Mercado_Alemanha':'Mercado[Pais] = "Germany"',
    'Sem_Acesso':'FALSE()',
}
roles=[dict(name=k,modelPermission='read',tablePermissions=[dict(name='Mercado',filterExpression=v)]) for k,v in ROLE_FILTERS.items()]
rels=[dict(name=f'Fato_{tb}',fromTable='Fato',fromColumn=c,toTable=tb,toColumn=c) for tb,c in [('Tempo','Data'),*dims]]

def project():
    write(DEST/(PROJECT+'.pbip'),dict(version='1.0',artifacts=[dict(report=dict(path=REPORT.name))],settings=dict(enableAutoRecovery=True)),'pbip/pbipProperties','1.0.0')
    write(MODEL/'definition.pbism',dict(version='4.0',settings=dict(qnaEnabled=False)),'item/semanticModel/definitionProperties','1.0.0')
    write(MODEL/'model.bim',dict(name=PROJECT,compatibilityLevel=1600,model=dict(culture='pt-BR',defaultPowerBIDataSourceVersion='powerBI_V3',sourceQueryCulture='en-US',
        expressions=[dict(name='CaminhoExcel',kind='m',expression='"" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]'),
                     dict(name='FonteFinanceira',kind='m',expression=source.splitlines())],
        tables=tabs,relationships=rels,roles=roles,
        annotations=[dict(name='__PBI_TimeIntelligenceEnabled',value='0')])))
    write(REPORT/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+MODEL.name))),'item/report/definitionProperties','2.0.0')
    write(REPORT/'definition/version.json',dict(version='2.0.0'),BASE+'versionMetadata','1.0.0')
    theme = 'CapstoneFinanceiro.json'
    write(REPORT/'StaticResources/RegisteredResources'/theme,dict(name='Capstone Financeiro',dataColors=['#277b91','#163950','#edb55b','#a34b45','#526984','#339b85'],background='#F0F5FA',foreground='#183650',tableAccent='#277B91'))
    write(REPORT/'definition/report.json',
          dict(themeCollection=dict(customTheme=dict(name=theme,reportVersionAtImport=dict(visual='2.6.0',report='3.1.0',page='2.3.0'),type='RegisteredResources')),
               resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name=theme,path=theme,type='CustomTheme')])]),
          BASE+'report','3.3.0')

def expression(kind,table,prop):
    return {kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':prop}}
def binding(table,field,kind='Column'):
    return dict(field=expression(kind,table,field),queryRef=f'{table}.{field}',nativeQueryRef=field)
def C(table,field):return binding(table,field)
def M(measure):return binding('Fato',measure,'Measure')
def literal(val):
    return {'expr':{'Literal':{'Value':val}}}
def label(text):
    return literal("'" + text.replace("'","''") + "'")
def alt_text(typ,title,roles):
    if typ=='slicer':
        return f'Filtro de {title.lower()}. Selecione uma opção para restringir os números desta página.'
    if typ=='cardVisual':
        return f'Indicador: {title}. Reflete os filtros aplicáveis e os mercados permitidos.'
    if typ=='lineChart':
        return 'Gráfico de linha. '+title+'. Eixo horizontal: mês. A tabela de referência está na documentação.'
    if typ=='tableEx':
        return 'Tabela. '+title+'. As linhas mostram os recortes; as colunas exibem as medidas identificadas nos cabeçalhos.'
    if typ=='clusteredBarChart':
        return 'Gráfico de barras. '+title+'. Compare os valores pelos nomes das categorias e medidas.'
    return title

orders={}
def chart(page,typ,title,x,y,w,h,roles,sort=None):
    pid=ident(page); vid=ident(page+title)
    i=orders.get(pid,0)+1
    orders[pid]=i
    query=dict(queryState={k:dict(projections=v) for k,v in roles.items()})
    if sort:
        query['sortDefinition']={'sort':[dict(field=sort[0]['field'],direction=sort[1])], 'isDefaultSort':False}
    visual=dict(visualType=typ,query=query,visualContainerObjects=dict(title=[dict(properties=dict(show=literal('true'),text=label(title))) ]))
    visual['visualContainerObjects']['general']=[dict(properties=dict(altText=label(alt_text(typ,title,roles))))]
    if typ=='cardVisual':
        visual['objects']={'value':[dict(properties=dict(fontSize=literal('28D')),selector=dict(id='default'))],
                           'label':[dict(properties=dict(fontSize=literal('10D')),selector=dict(id='default'))]}
        visual['visualContainerObjects']['title'][0]['properties']['show']=literal('false')
    if typ=='slicer':
        visual['objects']={'data':[dict(properties=dict(mode=label('Dropdown')))]}
    write(REPORT/'definition/pages'/pid/'visuals'/vid/'visual.json' ,dict(name=vid,position=dict(x=x,y=y,z=i*1000,height=h,width=w,tabOrder=i*1000),visual=visual),BASE+'visualContainer','2.9.0')
def cards(p,labels):
    for i,n in enumerate(labels):
        chart(p,'cardVisual',n,20+310*i,20,295,105,{'Data':[M(n)]})
def bars(p,title,x,y,w,h,cat,measures):
    chart(p,'clusteredBarChart',title,x,y,w,h,{'Category':[cat],'Y':[M(x) for x in measures]},(M(measures[0]),'Descending'))
def line(p,title,x,y,w,h,measures):
    a=C('Tempo','AnoMes')
    chart(p,'lineChart',title,x,y,w,h,{'Category':[a],'Y':[M(n) for n in measures]},(a,'Ascending'))
def matrix(p,title,x,y,w,h,axis,measures):
    chart(p,'tableEx',title,x,y,w,h,{'Values':[axis]+[M(n) for n in measures]})
def slicers(p):
    for i,(tab,field) in enumerate([('Tempo','Ano'),('Mercado','Pais'),('Segmento','Segmento')]):
        chart(p,'slicer',field,20+i*417,140,406,100,{'Values':[C(tab,field)]})
def pages():
    ps=['Painel executivo','Relatório de vendas','Relatório de lucro','Auditoria de acesso']
    write(REPORT/'definition/pages/pages.json',dict(pageOrder=[ident(p) for p in ps],activePageName=ident(ps[0])),BASE+'pagesMetadata','1.1.0')
    for p in ps:
        write(REPORT/'definition/pages'/ident(p)/'page.json',dict(name=ident(p),displayName=p,displayOption='FitToPage',height=720,width=1280),BASE+'page','2.1.0')
    p=ps[0]
    cards(p,['Vendas set-dez 2014','Lucro set-dez 2014','Margem set-dez 2014','Crescimento vendas set-dez'])
    matrix(p,'Comparação justa por país | setembro a dezembro',20,140,1240,240,C('Mercado','Pais'),
           ['Vendas set-dez 2013','Vendas set-dez 2014','Crescimento vendas set-dez','Margem set-dez 2013','Margem set-dez 2014','Variação margem set-dez (pp)'])
    line(p,'Evolução mensal das vendas',20,398,610,300,['Vendas líquidas'])
    bars(p,'Lucro set-dez por segmento',646,398,614,300,C('Segmento','Segmento'),['Lucro set-dez 2013','Lucro set-dez 2014'])
    p=ps[1]
    cards(p,['Vendas líquidas','Vendas brutas','Descontos','Unidades']);slicers(p)
    line(p,'Vendas líquidas por mês',20,252,1240,232,['Vendas líquidas'])
    bars(p,'Vendas por país',20,498,610,202,C('Mercado','Pais'),['Vendas líquidas'])
    bars(p,'Vendas por produto',646,498,614,202,C('Produto','Produto'),['Vendas líquidas'])
    p=ps[2]
    cards(p,['Lucro','Margem','Custo','Déficit de lucro']);slicers(p)
    bars(p,'Lucro por segmento',20,252,610,224,C('Segmento','Segmento'),['Lucro'])
    bars(p,'Margem por país',646,252,614,224,C('Mercado','Pais'),['Margem'])
    matrix(p,'Rentabilidade por produto',20,490,1240,207,C('Produto','Produto'),['Vendas líquidas','Custo','Lucro','Margem'])
    p=ps[3]
    cards(p,['Mercados visíveis','Linhas visíveis','Vendas líquidas','Lucro'])
    matrix(p,'Mercados visíveis e valores permitidos pela função',20,145,1240,354,C('Mercado','Pais'),
           ['Linhas visíveis','Vendas líquidas','Lucro','Margem'])
    bars(p,'Valores permitidos por mercado',20,515,1240,185,C('Mercado','Pais'),['Vendas líquidas'])

if __name__=='__main__':
    project();pages()
    (ROOT/'docs'/'FonteFinanceira.m').write_text(source+'\n',encoding='utf-8')
    (ROOT/'docs'/'Medidas.dax').write_text('\n\n'.join('MEASURE Fato[{}] = {}'.format(i['name'],i['expression']) for i in measures)+'\n',encoding='utf-8')
