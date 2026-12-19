"""Reconcilia os números diretamente do Excel oficial e gera evidências.
Uso: python scripts/audit.py /caminho/Financial.xlsx
"""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from html import escape
import sys, csv, json, re
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
E=ROOT/'docs/evidencias'
M2=Decimal('0.01')
def dec(v):
    return Decimal(str(v)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)
def pct(n,d): return n/d*100 if d else Decimal(0)
def fmt(v): return f'{v:,.2f}'.replace(',','@').replace('.',',').replace('@','.')
def mi(v): return f'{v/1000000:.2f}'.replace('.',',')+' mi'
def pct_str(x): return fmt(x)+'%'
def csv_write(name,header,rows):
    with (E/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';');w.writerow(header)
        for r in rows:w.writerow([format(x,'f') if isinstance(x,Decimal) else x for x in r])

def read(p):
    s=load_workbook(p,read_only=True,data_only=True).active
    it=s.values
    h=[str(x).strip() for x in next(it)]
    cols=['Date','Country','Segment','Product','Sales','COGS','Profit','Gross Sales','Discounts','Units Sold']
    assert set(cols)<=set(h),h
    return [dict(zip(h,r)) for r in it if any(v is not None for v in r)]

def group(rows, keys=()):
    d=defaultdict(lambda:[0,Decimal(0),Decimal(0),Decimal(0),Decimal(0),Decimal(0)])
    for r in rows:
        f=d[tuple(k(r) for k in keys)]
        f[0]+=1
        for i,c in enumerate(['Sales','COGS','Profit','Gross Sales','Discounts'],1):f[i]+=dec(r[c])
    for v in d.values(): assert v[1]-v[2]==v[3] and v[4]-v[5]==v[1],v
    return d
year=lambda r:r['Date'].year
mes=lambda r:r['Date'].strftime('%Y-%m')
c=lambda r:r['Country'].strip()
s=lambda r:r['Segment'].strip()
p=lambda r:r['Product'].strip()

def comparar(rows, by):
    sel=[r for r in rows if r['Date'].month>=9]
    g=group(sel,(year,by))
    result=[]
    for label in sorted({k[1] for k in g}):
        a,b=g[(2013,label)],g[(2014,label)]
        ma,mb=pct(a[3],a[1]),pct(b[3],b[1])
        result.append([label,a[1],b[1],a[3],b[3],pct(b[1]-a[1],a[1]),ma,mb,mb-ma])
    return result

def cells(t):return ''.join('<td>'+escape(fmt(x) if isinstance(x,Decimal) else str(x))+'</td>' for x in t)
def table(headers, rows):return '<div class="scroll"><table><thead><tr>'+''.join(f'<th scope="col">{escape(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+cells(r)+'</tr>' for r in rows)+'</tbody></table></div>'
def svg_overview(com,overall,enterprise):
    W,H=1170,565
    _,a,b,p13,p14,g,m13,m14,delta=overall
    def tx(x,y,t,style):return f'<text x="{x}" y="{y}" class="{style}">{escape(t)}</text>'
    rr=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t desc"><title id="t">Vendas e lucro no Financial Sample</title><desc id="desc">Comparação entre setembro e dezembro de 2013 e 2014. Todos os países aumentaram vendas, mas Canadá e Alemanha perderam margem.</desc>',
        '<style>text{font-family:system-ui,sans-serif}.big{font-size:31px;font-weight:750;fill:#142f48}.k{font-size:13px;font-weight:700;fill:#42576d}.body{font-size:17px;fill:#142f48}.small{font-size:14px;fill:#42576d}.inv{font-size:16px;fill:#fff}.name{font-weight:650;font-size:16px;fill:#183650}.warn{fill:#9e3830;font-weight:700;font-size:16px}.good{fill:#1d6259;font-weight:650;font-size:16px}</style>',
        f'<rect width="{W}" height="{H}" fill="#f0f5fa" rx="22"/>',
        tx(24,37,'VISÃO EXECUTIVA | FINANCIAL SAMPLE · SET–DEZ 2014 VS. SET–DEZ 2013','k'),
        tx(24,74,'Mais vendas nem sempre melhoram a margem','big')]
    cards=[('VENDAS 2014',mi(b)),('LUCRO 2014',mi(p14)),('MARGEM 2014',pct_str(m14)),('CRESCIMENTO DE VENDAS','+'+pct_str(g))]
    for i,(l,v) in enumerate(cards):
        x=24+i*285
        rr.extend([f'<rect x="{x}" y="95" width="268" height="87" rx="13" fill="white"/>',tx(x+16,124,l,'k'),tx(x+16,158,v,'big')])
    rr.extend([tx(24,224,'Mercado','k'),tx(345,224,'Vendas | variação (%)','k'),tx(925,224,'Margem | variação (pp)','k')])
    for i,(label,_,__,___,____,gr,ma,mb,ch) in enumerate(sorted(com,key=lambda r:r[5],reverse=True)):
        y=250+44*i
        rr.extend([f'<rect x="24" y="{y-14}" width="1122" height="38" rx="7" fill="{"#fff" if i%2==0 else "#e7eff7"}"/>',tx(40,y+10,{'United States of America':'Estados Unidos','Germany':'Alemanha','France':'França','Mexico':'México','Canada':'Canadá'}.get(label,label),'name'),
           f'<rect x="345" y="{y-5}" width="{int(gr*6)}" height="17" fill="#277b91" rx="4"/>',tx(355+int(gr*6),y+10,'+'+pct_str(gr),'small'),tx(980,y+10,('+' if ch>=0 else '')+fmt(ch)+' pp','good' if ch>=0 else 'warn')])
    rr.extend(['<rect x="24" y="484" width="1122" height="51" rx="12" fill="#173950"/>',tx(43,515,'Prioridade: investigar a compressão de margem no Canadá e na Alemanha, e a perda absoluta em Enterprise.','inv'),'</svg>'])
    return '\n'.join(rr)

def run(path):
    rows=read(path)
    assert len(rows)==700 and len({tuple(r.values()) for r in rows})==700
    assert all(all(r[k] is not None for k in ('Date','Country','Segment','Product','Sales','COGS','Profit','Units Sold')) for r in rows)
    assert all(dec(r['Sales'])==dec(r['Gross Sales'])-dec(r['Discounts']) and dec(r['Profit'])==dec(r['Sales'])-dec(r['COGS']) for r in rows)
    assert min(r['Date'].strftime('%Y-%m') for r in rows)=='2013-09'
    assert max(r['Date'].strftime('%Y-%m') for r in rows)=='2014-12'
    t=group(rows)[()]
    assert [v.quantize(M2) for v in t[1:4]]==[Decimal('118726350.26'), Decimal('101832648.00'), Decimal('16893702.26')]
    by_month=group(rows,(mes,)); by_market=group(rows,(c,)); by_prod=group(rows,(p,)); by_segment=group(rows,(s,))
    assert len(by_month)==16 and len(by_market)==5 and len(by_prod)==6 and len(by_segment)==5
    for g in [by_month,by_market,by_prod,by_segment]:
        for pos in range(6):assert sum(v[pos] for v in g.values())==t[pos]
    combos=group(rows,(mes,c))
    assert len(combos)==80
    for key,v in combos.items():
        m,country=key
        raw=[r for r in rows if mes(r)==m and c(r)==country]
        assert v[1]==sum(dec(r['Sales']) for r in raw) and v[3]==sum(dec(r['Profit']) for r in raw)
    com=comparar(rows,c); byseg=comparar(rows,s); byprod=comparar(rows,p)
    allwin=comparar(rows,lambda r:'Todos')[0]
    ca=next(r for r in com if r[0]=='Canada'); de=next(r for r in com if r[0]=='Germany')
    ent=next(r for r in byseg if r[0]=='Enterprise')
    assert (ca[5]>0 and ca[8]<0 and de[5]>0 and de[8]<0 and ent[4]<ent[3]<0)
    assert sorted({mes(r)[5:] for r in rows if r['Date'].month>=9 and year(r)==2013})==['09','10','11','12']
    assert sorted({mes(r)[5:] for r in rows if r['Date'].month>=9 and year(r)==2014})==['09','10','11','12']
    hs=['Recorte','Vendas 2013','Vendas 2014','Lucro 2013','Lucro 2014','Variação vendas (%)','Margem 2013 (%)','Margem 2014 (%)','Variação margem (pp)']
    for name,g in [('mercados',com),('segmentos',byseg),('produtos',byprod)]:
        csv_write('set-dez_'+name+'.csv',hs,[allwin,*g])
    csv_write('mes-mercado.csv',['Mês','País','Linhas','Vendas','Custo','Lucro','Venda bruta','Descontos','Margem (%)'],
       [[*key,*v,pct(v[3],v[1])] for key,v in sorted(combos.items())])
    csv_write('total.csv',['Linhas','Vendas','Custo','Lucro','Venda bruta','Descontos','Margem (%)'],[[*t,pct(t[3],t[1])]])
    model=json.loads((ROOT/'powerbi/VendasELucro.SemanticModel/model.bim').read_text())
    seg=[['Sem função simulada',len(rows),len(by_market),t[1],t[3],'Todos os mercados']]
    for rule in model['model']['roles']:
        filt=rule['tablePermissions'][0]
        assert filt['name']=='Mercado'
        dax=filt['filterExpression']
        match=re.fullmatch(r'Mercado\[Pais\] = "(Canada|Germany)"',dax)
        sub=[] if dax=='FALSE()' else [r for r in rows if match and c(r)==match[1]]
        vals=group(sub).get((), [0,Decimal(0),Decimal(0),Decimal(0)])
        markets=sorted({c(r) for r in sub})
        if rule['name']=='Sem_Acesso':
            assert not sub and not markets and dax=='FALSE()'
        else:
            expected={'Mercado_Canada':'Canada','Mercado_Alemanha':'Germany'}[rule['name']]
            assert markets==[expected] and len(sub)==140
            assert vals[1]==by_market[(expected,)][1]
            assert all(c(x)==expected for x in sub)
            proibido='Germany' if expected=='Canada' else 'Canada'
            assert not [x for x in sub if c(x)==proibido]
        seg.append([rule['name'],len(sub),len(markets),vals[1],vals[3],', '.join(markets) or 'Nenhum'])
    csv_write('rls-oraculo.csv',['Função','Linhas esperadas','Mercados esperados','Vendas esperadas (0 no CSV se vazio)','Lucro esperado (0 no CSV se vazio)','Países permitidos'],seg)
    st={'linhas':len(rows),'combinacoes_mes_mercado':len(combos),'grao':'linha do Financial Sample; não é pedido individual',
        'testes':['chaves de campos presentes','unicidade das linhas completas','venda bruta menos desconto = venda líquida','venda líquida menos custo = lucro informado','reconciliação por mês, país, produto e segmento','80 cruzamentos mês × país conferidos','meses equivalentes e sinal de margem/lucro conferidos'],
        'rls_simulacao':'três funções e controle sem filtro; teste Python, não motor DAX',
        'desktop':'não executado neste ambiente','service':'não publicado'}
    (E/'validacao.json').write_text(json.dumps(st,ensure_ascii=False,indent=2)+'\n')
    picture=svg_overview(com,allwin,ent)
    (ROOT/'docs/assets/painel-executivo.svg').write_text(picture,encoding='utf-8')
    ds=lambda r:[r[0],r[5].quantize(M2),r[6].quantize(M2),r[7].quantize(M2),r[8].quantize(M2)]
    def by_dim(g):return [[key[0],v[0],v[1],v[2],v[3],pct(v[3],v[1]).quantize(M2)] for key,v in sorted(g.items())]
    k=['Recorte','Linhas','Vendas','Custo','Lucro','Margem (%)']
    decs=f'''<ol><li><b>Canadá:</b> vendas +{pct_str(ca[5])}, margem {fmt(ca[8])} p.p. <b>Alemanha:</b> vendas +{pct_str(de[5])}, margem {fmt(de[8])} p.p. Acompanhar preço, desconto, custos e mix antes de mexer no volume.</li><li><b>Enterprise:</b> vendas +{pct_str(ent[5])}, mas o prejuízo aumentou de {fmt(abs(ent[3]))} para {fmt(abs(ent[4]))}. Revisar contribuição por produto e desconto nesse segmento.</li></ol>'''
    body=f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Vendas e Lucro | Visualização de referência</title><style>body{{font:16px/1.55 system-ui;color:#183650;margin:0;background:#eff4f8}}main{{max-width:1170px;padding:1.2rem;margin:auto}}section{{background:white;padding:1.1rem 1.5rem;border-radius:16px;margin:1rem 0}}svg{{display:block;width:100%;height:auto}}nav a{{margin-right:1rem}}a{{color:#155d7c}}small{{color:#42576d}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;min-width:630px}}th,td{{text-align:right;padding:.48rem;border-bottom:1px solid #d7e3ed}}th:first-child,td:first-child{{text-align:left}}thead{{background:#e7eff7}}h1,h2,h3{{margin-top:.35rem}}</style><main><h1>Vendas e lucro | Capstone de Power BI</h1><p>Prévia offline com números calculados do Excel <strong>Financial Sample</strong>. Não é captura do Power BI Desktop nem publicação no Service.</p><nav aria-label="Seções"><a href="#executivo">Painel executivo</a><a href="#vendas">Relatório de vendas</a><a href="#lucro">Relatório de lucro</a></nav><section id="executivo"><h2>Painel executivo</h2>{picture}<h3>Leitura para decisão</h3>{decs}<p>As comparações usam os mesmos quatro meses de cada ano, pois 2013 não tem janeiro a agosto. A margem é lucro total dividido por vendas líquidas totais.</p>{table(['Mercado','Vendas Δ (%)','Margem 2013 (%)','Margem 2014 (%)','Margem Δ (pp)'],[ds(r) for r in com])}</section><section id="vendas"><h2>Relatório de vendas</h2><p>Visão do período completo: set./2013 a dez./2014. Valores monetários nas unidades da base, sem conversão cambial.</p>{table(k,by_dim(by_month))}</section><section id="lucro"><h2>Relatório de lucro</h2><p>Visão acumulada do período completo por produto e por segmento. Totais não são médias de percentuais.</p><h3>Produto</h3>{table(k,by_dim(by_prod))}<h3>Segmento</h3>{table(k,by_dim(by_segment))}</section><footer>Fonte: <a href="https://learn.microsoft.com/pt-br/power-bi/create-reports/sample-financial-download">Financial Sample da Microsoft</a> · Reprodução independente do roteiro comercial Coursera.</footer></main></html>'''
    (ROOT/'preview/index.html').write_text(body,encoding='utf-8')
    print(json.dumps(st,ensure_ascii=False))

if __name__=='__main__': run(Path(sys.argv[1]))
