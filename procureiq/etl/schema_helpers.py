"""Build compact, strictly typed local deployment documents. No database writes."""
import argparse, json, csv, hashlib
from pathlib import Path
from decimal import Decimal
from collections import Counter
from datetime import datetime

S={'bsonType':'string','minLength':1}; N={'bsonType':['string','null']}; B={'bsonType':'bool'}; I={'bsonType':'int','minimum':0}; D={'bsonType':'date'}; M={'bsonType':'decimal','minimum':0}; P={'bsonType':'decimal','minimum':0,'maximum':100}
def obj(p): return {'bsonType':'object','required':list(p),'additionalProperties':False,'properties':p}
def arr(s,minimum=0): return {'bsonType':'array','items':s,'minItems':minimum}
allocation=obj({'supplier_id':S,'supplier_country':N,'supplier_country_code':N,'supplier_contract_amount_usd':M,'is_zero_value':B,'unknown_supplier_id':B})
schemas={
'contract_awards':obj({'_id':S,'project_id':S,'region':N,'borrower_country':S,'borrower_country_code':N,'procurement_category':S,'procurement_method':S,'project_global_practice':N,'contract_signing_date':D,'fiscal_year':{'bsonType':'int','minimum':2020,'maximum':2027},'in_analysis_scope':B,'supplier_allocations':arr(allocation,1),'supplier_count':{'bsonType':'int','minimum':1},'contract_value_usd':M}),
'suppliers':obj({'_id':S,'observations':arr(obj({'name':N,'country':N,'country_code':N}),1),'name_conflict':B,'country_code_conflict':B,'unknown_supplier_id':B}),
'projects':obj({'_id':S,'project_name':S,'country':N,'region':N,'project_status':N,'sectors':arr(obj({'major_sector':N,'sector':N,'sector_percent':P}))})}

def nullable(v): return None if isinstance(v,str) and v.strip().lower() in ('null','') else v

def project(d):
    return {**{k:nullable(d[k]) for k in ['_id','project_name','country','region','project_status']},'sectors':[{'major_sector':nullable(s['major_sector']),'sector':nullable(s['sector']),'sector_percent':{'$numberDecimal':str(Decimal(s['sector_percent']))}} for s in d['sectors']]}
def supplier(d):
    return {'_id':d['_id'],'observations':[ {k:nullable(v) for k,v in o.items()} for o in d['observations']], 'name_conflict':d['name_conflict'],'country_code_conflict':d['country_code_conflict'],'unknown_supplier_id':d['_id']=='0'}
def contract(d):
    keys=['_id','project_id','region','borrower_country','borrower_country_code','procurement_category','procurement_method','project_global_practice','contract_signing_date','fiscal_year','in_analysis_scope','supplier_count','contract_value_usd']
    result={k:nullable(d[k]) for k in keys}
    result['supplier_allocations']=[{**{k:nullable(a[k]) for k in ['supplier_id','supplier_country','supplier_country_code','supplier_contract_amount_usd','is_zero_value']},'unknown_supplier_id':a['supplier_id']=='0'} for a in d['supplier_allocations']]
    return result

def typ(v):
    if v is None:return 'null'
    if isinstance(v,bool):return 'bool'
    if isinstance(v,str):return 'string'
    if isinstance(v,int):return 'int'
    if isinstance(v,float):return 'double'
    if isinstance(v,list):return 'array'
    if isinstance(v,dict):
        if set(v)=={'$date'}:return 'date'
        if set(v)=={'$numberDecimal'}:return 'decimal'
        return 'object'
    raise ValueError(type(v))
def validate(v,s,path=''):
    t=typ(v); allowed=s['bsonType']; assert t in ([allowed] if isinstance(allowed,str) else allowed),(path,t,allowed)
    if t=='object':
        assert set(v)==set(s['required']),(path,set(v)^set(s['required']))
        for k,x in v.items():validate(x,s['properties'][k],path+'.'+k)
    elif t=='array':
        assert len(v)>=s.get('minItems',0),path
        for x in v:validate(x,s['items'],path+'[]')
    elif t=='string':
        assert len(v)>=s.get('minLength',0),path
        assert 'enum' not in s or v in s['enum'],path
    elif t in ('int','decimal'):
        n=Decimal(v['$numberDecimal']) if t=='decimal' else v
        assert (not isinstance(n,Decimal) or n.is_finite()) and n>=s.get('minimum',n) and n<=s.get('maximum',n),path
    elif t=='date':datetime.fromisoformat(v['$date'].replace('Z','+00:00'))

def bson_size(d):
    # BSON wire-format byte calculation for observed EJSON types; no driver needed.
    def value_size(v):
        t=typ(v)
        if t=='string':return 5+len(v.encode('utf-8'))
        if t=='null':return 0
        if t=='bool':return 1
        if t=='int':return 4 if -2**31<=v<2**31 else 8
        if t in ('date','double'):return 8
        if t=='decimal':return 16
        if t=='array':return bson_size({str(i):x for i,x in enumerate(v)})
        return bson_size(v)
    return 5+sum(2+len(k.encode('utf-8'))+value_size(v) for k,v in d.items())

def run(src,out):
    out.mkdir(parents=True,exist_ok=True); target=out/'deployment_ready';target.mkdir(exist_ok=True)
    stats={}; ids={}; counts=Counter(); money=Counter(); unknown=Counter()
    for name,fn in [('projects',project),('suppliers',supplier),('contract_awards',contract)]:
        n=full=compact=maxsize=0; seen=set()
        with (src/f'{name}.jsonl').open(encoding='utf-8') as inp,(target/f'{name}.jsonl').open('w',encoding='utf-8') as dest:
            for line in inp:
                raw=json.loads(line); d=fn(raw);validate(d,schemas[name],name); assert d['_id'] not in seen; seen.add(d['_id'])
                n+=1; full+=bson_size(raw); size=bson_size(d);compact+=size;maxsize=max(maxsize,size);assert size<16*1024**2
                if name=='contract_awards':
                    assert d['project_id'] in ids['projects']; aa=d['supplier_allocations']; assert len(aa)==d['supplier_count']==len({a['supplier_id'] for a in aa}); assert d['in_analysis_scope']==(2020<=d['fiscal_year']<=2026)
                    dt=datetime.fromisoformat(d['contract_signing_date']['$date'].replace('Z','+00:00'));assert d['fiscal_year']==dt.year+(dt.month>=7)
                    total=Decimal(0)
                    for a in aa:
                        assert a['supplier_id'] in ids['suppliers']; v=Decimal(a['supplier_contract_amount_usd']['$numberDecimal']); total+=v; assert a['is_zero_value']==(v==0)
                        for label,yes in [('global_all',True),('india_all',a['supplier_country_code']=='IN'),('global_scope',d['in_analysis_scope']),('india_scope',d['in_analysis_scope'] and a['supplier_country_code']=='IN')]:
                            if yes:counts[label]+=1;money[label]+=v
                        if a['unknown_supplier_id']:unknown['unknown_supplier_id']+=1
                        if a['supplier_country_code'] is None:unknown['unknown_supplier_country']+=1
                    assert total==Decimal(d['contract_value_usd']['$numberDecimal'])
                dest.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
        ids[name]=seen;stats[name]={'documents':n,'full_bson_bytes_estimate':full,'compact_bson_bytes_estimate':compact,'max_compact_document_bytes':maxsize}
        print(name,stats[name],flush=True)
    assert dict(counts)=={'global_all':301238,'india_all':36051,'global_scope':293344,'india_scope':35889}
    expected={'global_all':'140560379072.53','india_all':'11474043825.78','global_scope':'133084063963.62','india_scope':'11143094164.81'}
    assert all(money[k]==Decimal(v) for k,v in expected.items())
    assert {k:v['documents'] for k,v in stats.items()}=={'projects':3188,'suppliers':192829,'contract_awards':288703}
    (out/'schema_validators.json').write_text(json.dumps({k:{'$jsonSchema':v} for k,v in schemas.items()},indent=2))
    (out/'architecture_validation.json').write_text(json.dumps({'collections':stats,'allocations':dict(counts),'usd':{k:str(v) for k,v in money.items()},'unknowns':dict(unknown),'validation':'PASS: each compact document locally validated; references, totals and IDs checked; server validation not executed'},indent=2))
    # Explicit deployment script, not executed here. Fails if target collection already contains data.
    js='const target = db.getSiblingDB("procureiq_analytics");\nconst validators = '+json.dumps({k:{'$jsonSchema':v} for k,v in schemas.items()},indent=2)+';\nfor (const name of Object.keys(validators)) { if (!target.getCollectionNames().includes(name) || target.getCollection(name).countDocuments({}) !== 0) throw new Error("Expected existing empty collection: "+name); }\nfor (const [name, validator] of Object.entries(validators)) { const result=target.runCommand({collMod:name,validator,validationLevel:"strict",validationAction:"error"}); if (!result.ok) throw new Error(JSON.stringify(result)); printjson(result); }\n'
    (out/'apply_validators.mongosh.js').write_text(js)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--staging-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();run(a.staging_dir,a.out_dir)
