from collections import defaultdict
from statistics import median
from decimal import Decimal
from .analytics import matches, as_decimal
BOUNDS=[100000,500000,1000000,5000000,10000000,20000000,50000000,100000000]
Z=Decimal(0)
def commercial_pipeline(q):
    v='$contract_value_usd';t={'$and':[{'$gte':[v,1000000]},{'$lte':[v,20000000]}]}
    return [{'$match':q},{'$facet':{'sizes':[{'$bucket':{'groupBy':v,'boundaries':BOUNDS,'default':'100M+','output':{'contracts':{'$sum':1},'value':{'$sum':v}}}}],'methods':[{'$group':{'_id':'$procurement_method','contracts':{'$sum':1},'value':{'$sum':v},'targetContracts':{'$sum':{'$cond':[t,1,0]}},'targetValue':{'$sum':{'$cond':[t,v,0]}}}},{'$sort':{'value':-1}}],'summary':[{'$group':{'_id':None,'contracts':{'$sum':1},'value':{'$sum':v},'median':{'$median':{'input':v,'method':'approximate'}}}}]}}]
def offline_commercial(rows,q):
    b=defaultdict(lambda:dict(contracts=0,value=Z));m=defaultdict(lambda:dict(contracts=0,value=Z,targetContracts=0,targetValue=Z));vs=[]
    for d in rows:
        if not matches(d,q):continue
        v=as_decimal(d['contract_value_usd']);vs.append(v);key=next((lo for lo,hi in zip(BOUNDS,BOUNDS[1:]) if lo<=v<hi),'100M+');g=b[key];g['contracts']+=1;g['value']+=v;g=m[d['procurement_method']];g['contracts']+=1;g['value']+=v
        if 1000000<=v<=20000000:g['targetContracts']+=1;g['targetValue']+=v
    return {'sizes':[dict(_id=k,**b[k]) for k in BOUNDS[:-1]+['100M+'] if k in b],'methods':sorted([dict(_id=k,**v) for k,v in m.items()],key=lambda x:-x['value']),'summary':[dict(_id=None,contracts=len(vs),value=sum(vs,Z),median=median(vs))] if vs else []}
def validate_commercial(r,overview):
    for k in ['sizes','methods']:
        if sum(x['contracts'] for x in r[k])!=overview['contracts'] or sum((as_decimal(x['value']) for x in r[k]),Z)!=as_decimal(overview['value']):raise ValueError('Commercial reconciliation failed')
    if sum(x['targetContracts'] for x in r['methods'])!=overview['targetContracts'] or sum((as_decimal(x['targetValue']) for x in r['methods']),Z)!=as_decimal(overview['targetValue']):raise ValueError('Target reconciliation failed')
    return r
