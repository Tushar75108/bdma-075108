from decimal import Decimal
from collections import defaultdict
import json
from pathlib import Path
from .query_adapter import as_decimal

DIMENSIONS={'annual':'fiscal_year','regions':'region','markets':'borrower_country','practices':'project_global_practice','methods':'procurement_method'}
FILTERS={'market':'borrower_country','region':'region','method':'procurement_method'}

def build_match(years, market=None, region=None, method=None, target=False):
    if not years or not set(years)<= {2024,2025,2026}: raise ValueError('Select valid fiscal years')
    q={'in_analysis_scope':True,'procurement_category':'Works','fiscal_year':{'$in':sorted(set(years))},'contract_value_usd':{'$gte':1000000 if target else 100000}}
    if target:q['contract_value_usd']['$lte']=20000000
    for k,v in [('market',market),('region',region),('method',method)]:
        if v is not None:q[FILTERS[k]]=v
    return q

def pipeline(q):
    val='$contract_value_usd'; amt='$supplier_allocations.supplier_contract_amount_usd'
    base={'contracts':{'$sum':1},'value':{'$sum':val}}
    facets={k:[{'$group':{'_id':'$'+v,**base}},{'$sort':{'_id':1} if k=='annual' else {'value':-1,'_id':1}}] for k,v in DIMENSIONS.items()}
    target={'$and':[{'$gte':[val,1000000]},{'$lte':[val,20000000]}]}
    facets['overview']=[{'$group':{'_id':None,**base,'allocations':{'$sum':'$supplier_count'},'projects':{'$addToSet':'$project_id'},'targetContracts':{'$sum':{'$cond':[target,1,0]}},'targetValue':{'$sum':{'$cond':[target,val,0]}}}},{'$set':{'projects':{'$size':'$projects'}}}]
    facets['suppliers']=[{'$unwind':'$supplier_allocations'},{'$group':{'_id':None,'total':{'$sum':amt},'india':{'$sum':{'$cond':[{'$eq':['$supplier_allocations.supplier_country_code','IN']},amt,0]}}}}]
    return [{'$match':q},{'$facet':facets}]

def load_snapshot(path=None):
    path=path or Path(__file__).resolve().parents[1]/'data'/'contract_awards.json'
    return json.loads(Path(path).read_text())

def matches(d,q):
    for k,v in q.items():
        actual=d.get(k)
        if isinstance(v,dict):
            if '$in' in v and actual not in v['$in']:return False
            if '$gte' in v and as_decimal(actual)<v['$gte']:return False
            if '$lte' in v and as_decimal(actual)>v['$lte']:return False
        elif actual!=v:return False
    return True

def offline(rows,q):
    groups={k:defaultdict(lambda:{'contracts':0,'value':Decimal(0)}) for k in DIMENSIONS}
    o={'_id':None,'contracts':0,'value':Decimal(0),'allocations':0,'targetContracts':0,'targetValue':Decimal(0)}; s={'_id':None,'total':Decimal(0),'india':Decimal(0)}; projects=set()
    for d in rows:
        if not matches(d,q):continue
        v=as_decimal(d['contract_value_usd']);o['contracts']+=1;o['value']+=v;o['allocations']+=d['supplier_count'];projects.add(d['project_id'])
        if 1000000<=v<=20000000:o['targetContracts']+=1;o['targetValue']+=v
        for k,f in DIMENSIONS.items():
            g=groups[k][d.get(f)];g['contracts']+=1;g['value']+=v
        for a in d['supplier_allocations']:
            av=as_decimal(a['supplier_contract_amount_usd']);s['total']+=av
            if a.get('supplier_country_code')=='IN':s['india']+=av
    o['projects']=len(projects)
    result={k:sorted([{'_id':n,**g} for n,g in gs.items()],key=(lambda x:x['_id']) if k=='annual' else (lambda x:(-x['value'],str(x['_id'])))) for k,gs in groups.items()}
    return {**result,'overview':[o] if o['contracts'] else [],'suppliers':[s] if o['contracts'] else []}

def validate(r):
    o=r['overview'][0] if r['overview'] else {'value':0,'contracts':0};s=r['suppliers'][0] if r['suppliers'] else {'total':0}
    if as_decimal(o['value'])!=as_decimal(s['total']):raise ValueError('Allocation reconciliation failed')
    for k in DIMENSIONS:
        if sum(x['contracts'] for x in r[k])!=o['contracts'] or sum((as_decimal(x['value']) for x in r[k]),Decimal(0))!=as_decimal(o['value']):raise ValueError(k+' reconciliation failed')
    return r

def annual_growth(rows):
    out=[];prev=None
    for row in sorted(rows,key=lambda x:x['_id']):
        year=row['_id'];v=as_decimal(row['value']);growth=None
        if prev and year==prev[0]+1 and prev[1]>0:growth=float((v/prev[1]-1)*100)
        out.append({'Year':year,'Award value ($M)':float(v/1000000),'Contracts':row['contracts'],'YoY (%)':growth});prev=(year,v)
    return out
