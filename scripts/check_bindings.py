"""Valida o vínculo entre o PBIR e as colunas/medidas do modelo local."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'powerbi'
p=next(R.glob('*.pbip'))
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
r=R/read(p)['artifacts'][0]['report']['path']
m=(r/read(r/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
data=read(m/'model.bim')['model']
tables={x['name']:x for x in data['tables']}
for rel in data['relationships']:
 for side in ('from','to'):
  assert rel[side+'Column'] in {a['name'] for a in tables[rel[side+'Table']]['columns']}
allowed={'cardVisual':{'Data'},'clusteredBarChart':{'Y','Category'},'lineChart':{'Y','Category'},
         'tableEx':{'Values'},'slicer':{'Values'}}
pg=r/'definition/pages'
idx=read(pg/'pages.json')
assert idx['activePageName'] in idx['pageOrder']
n=0
for pid in idx['pageOrder']:
 page=read(pg/pid/'page.json');assert page['name']==pid
 occupied=[];orders=set()
 for f in sorted((pg/pid/'visuals').glob('*/visual.json')):
  d=read(f);b=d['position'];v=d['visual'];assert d['name']==f.parent.name
  rect=(b['x'],b['y'],b['x']+b['width'],b['y']+b['height'])
  assert 0<=rect[0]<rect[2]<=page['width'] and 0<=rect[1]<rect[3]<=page['height']
  assert not any(max(rect[0],a[0])<min(rect[2],a[2]) and max(rect[1],a[1])<min(rect[3],a[3]) for a in occupied)
  occupied.append(rect)
  alt=v['visualContainerObjects']['general'][0]['properties']['altText']['expr']['Literal']['Value']
  assert 25 <= len(alt) <= 250 and b['tabOrder']==b['z']
  assert b['tabOrder'] not in orders
  orders.add(b['tabOrder'])
  qs=v['query']['queryState'];assert set(qs)==allowed[v['visualType']]
  all_expr=[x['field'] for q in qs.values() for x in q['projections']]
  all_expr.extend(x['field'] for x in v['query'].get('sortDefinition',{}).get('sort',[]))
  for fex in all_expr:
   k,t=next(iter(fex.items()));table=tables[t['Expression']['SourceRef']['Entity']]
   assert t['Property'] in {a['name'] for a in table.get('measures' if k=='Measure' else 'columns',[])},fex
  n+=1
assert n==33,n
assert len(idx['pageOrder'])==4
role_data=data['roles']
assert {r['name'] for r in role_data}=={'Mercado_Canada','Mercado_Alemanha','Sem_Acesso'}
assert all(r['modelPermission']=='read' and not r.get('members') and
           [t['name'] for t in r['tablePermissions']]==['Mercado'] for r in role_data)
assert any(rel['fromTable']=='Fato' and rel['toTable']=='Mercado' and
           rel.get('crossFilteringBehavior','oneDirection')=='oneDirection' for rel in data['relationships'])
print(f'{len(idx["pageOrder"])} páginas, {n} visuais, {len(tables)} tabelas e {len(data["relationships"])} relações: vínculos e layout verificados.')
