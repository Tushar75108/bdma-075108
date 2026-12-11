"""Shared supplier analytics, live MongoDB and offline Decimal implementation."""
from collections import defaultdict
from decimal import Decimal, localcontext
from .analytics import matches, as_decimal
A='$supplier_allocations.supplier_contract_amount_usd'
I={'$eq':['$supplier_allocations.supplier_country_code','IN']}
K={'$eq':['$supplier_allocations.unknown_supplier_id',False]}
M={'market':'$borrower_country','code':'$borrower_country_code'}
U={'$eq':['$supplier_allocations.supplier_country_code',None]}
def cond(test,yes=A,no=0):return {'$cond':[test,yes,no]}
def share(n,d,scale=100):return {'$cond':[{'$gt':[d,0]},{'$multiply':[scale,{'$divide':[n,d]}]},None]}
def supplier_pipeline(q):
    comp=[{'$group':{'_id':{**M,'supplier':'$supplier_allocations.supplier_id','known':K},'value':{'$sum':A}}},{'$sort':{'value':-1,'_id.supplier':1}},{'$group':{'_id':{'market':'$_id.market','code':'$_id.code'},'total':{'$sum':'$value'},'knownValue':{'$sum':cond('$_id.known','$value')},'knownSuppliers':{'$sum':cond('$_id.known',1)},'squares':{'$sum':cond('$_id.known',{'$multiply':['$value','$value']})},'ranked':{'$push':{'known':'$_id.known','value':'$value'}}}}]
    top={'$sum':{'$map':{'input':{'$slice':[{'$filter':{'input':'$ranked','as':'r','cond':'$$r.known'}},5]},'as':'r','in':'$$r.value'}}}
    comp += [{'$set':{'coverage':share('$knownValue','$total'),'hhi':share('$squares',{'$multiply':['$knownValue','$knownValue']},10000),'cr5':share(top,'$knownValue')}},{'$unset':['ranked','squares']},{'$sort':{'total':-1}}]
    def grouped(key,sort):return [{'$group':{'_id':key,'total':{'$sum':A},'india':{'$sum':cond(I)},'allocations':{'$sum':cond(I,1)}}},{'$sort':sort}]
    return [{'$match':q},{'$unwind':'$supplier_allocations'},{'$facet':{'competition':comp,'markets':grouped(M,{'india':-1}),'annual':grouped('$fiscal_year',{'_id':1}),'split':[{'$match':{'supplier_allocations.supplier_country_code':'IN'}},{'$group':{'_id':cond({'$eq':['$borrower_country_code','IN']},'India','Other borrower labels'),'value':{'$sum':A},'allocations':{'$sum':1},'contracts':{'$addToSet':'$_id'}}},{'$project':{'value':1,'allocations':1,'contracts':{'$size':'$contracts'}}}], 'quality':[{'$group':{'_id':None,'total':{'$sum':A},'unknown':{'$sum':cond(U)},'unknownRows':{'$sum':cond(U,1)}}}]}}]
def offline_suppliers(rows,q):
    Z=Decimal(0)
    def agg():return {'total':Z,'india':Z,'allocations':0}
    markets=defaultdict(agg); annual=defaultdict(agg); suppliers=defaultdict(lambda:defaultdict(Decimal)); split=defaultdict(lambda:{'value':Z,'allocations':0,'contracts':set()}); quality={'_id':None,'total':Z,'unknown':Z,'unknownRows':0}
    for d in rows:
        if not matches(d,q):continue
        key=(d.get('borrower_country'),d.get('borrower_country_code'))
        for a in d['supplier_allocations']:
            v=as_decimal(a['supplier_contract_amount_usd']); ind=a.get('supplier_country_code')=='IN';quality['total']+=v
            if a.get('supplier_country_code') is None:quality['unknown']+=v;quality['unknownRows']+=1
            for g in (markets[key],annual[d['fiscal_year']]):
                g['total']+=v
                if ind:g['india']+=v;g['allocations']+=1
            suppliers[key][(a['supplier_id'],a.get('unknown_supplier_id') is False)]+=v
            if ind:
                g=split['India' if key[1]=='IN' else 'Other borrower labels'];g['value']+=v;g['allocations']+=1;g['contracts'].add(d['_id'])
    def ident(k):return {'market':k[0],'code':k[1]}
    comp=[]
    with localcontext() as ctx:
        ctx.prec=34
        for k,vs in suppliers.items():
            total=sum(vs.values(),Z); vals=sorted((v for (_,known),v in vs.items() if known),reverse=True); kv=sum(vals,Z)
            comp.append({'_id':ident(k),'total':total,'knownValue':kv,'knownSuppliers':len(vals),'coverage':100*kv/total if total else None,'hhi':10000*sum((v*v for v in vals),Z)/(kv*kv) if kv else None,'cr5':100*sum(vals[:5],Z)/kv if kv else None})
    return {'competition':sorted(comp,key=lambda x:-x['total']),'markets':sorted([{'_id':ident(k),**v} for k,v in markets.items()],key=lambda x:-x['india']),'annual':[{'_id':k,**v} for k,v in sorted(annual.items())],'split':[{'_id':k,**v,'contracts':len(v['contracts'])} for k,v in split.items()],'quality':[quality] if markets else []}
def validate_suppliers(r,expected_total=None,expected_india=None):
    z=Decimal(0);q=r['quality'][0] if r['quality'] else {'total':0,'unknown':0,'unknownRows':0}; total=as_decimal(q['total'])
    for k in ['competition','markets','annual']:
        if sum((as_decimal(x['total']) for x in r[k]),z)!=total:raise ValueError(k+' total mismatch')
    india=sum((as_decimal(x['india']) for x in r['markets']),z)
    if india!=sum((as_decimal(x['india']) for x in r['annual']),z) or india!=sum((as_decimal(x['value']) for x in r['split']),z):raise ValueError('Indian value mismatch')
    if expected_total is not None and total!=as_decimal(expected_total):raise ValueError('Contract value mismatch')
    if expected_india is not None and india!=as_decimal(expected_india):raise ValueError('Overview Indian value mismatch')
    return r
