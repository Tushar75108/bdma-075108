"""Reproduce the Lite selection and verify against all three original World Bank files."""
import argparse,csv,json,zipfile,hashlib
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal
from datetime import datetime
import openpyxl
from schema_helpers import schemas,validate,bson_size,nullable

def amount(v):return Decimal(v['$numberDecimal'])
def clean(v):return nullable(v.strip()) if isinstance(v,str) else v

def main(root,out):
 out.mkdir(parents=True,exist_ok=True)
 global_file=next(root.glob('contract_awards_in_investment_project_financing_since_fy_2020*.csv'))
 india_file=next(root.glob('contract_awards_in_investment_project_financing_with_indian_suppliers*.csv'))
 workbook=root/'all.xlsx'; stage=root/'ProcureIQ_Phase3_Deployment_Ready.zip'
 # Independently select all complete contracts in the raw global dataset.
 totals=defaultdict(Decimal); records=defaultdict(list)
 with global_file.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['Fiscal Year'] in ('2024','2025','2026') and r['Procurement Category'].strip()=='Works':
    key=r['WB Contract Number'].strip(); totals[key]+=Decimal(r['Supplier Contract Amount (USD)']);records[key].append(r)
 ids={k for k,v in totals.items() if v>=100000}
 raw={ (k,r['Supplier ID'].strip()):r for k in ids for r in records[k]}; assert len(raw)==sum(len(records[k]) for k in ids)
 schemas['contract_awards']['properties']['fiscal_year'].update(minimum=2024,maximum=2026)
 schemas['contract_awards']['properties']['procurement_category']={**schemas['contract_awards']['properties']['procurement_category'], 'enum':['Works']}
 schemas['contract_awards']['properties']['contract_value_usd']={'bsonType':'decimal','minimum':100000}
 data={}; selected=[]; observed=defaultdict(set); expected_india={}; keys=set(); years=defaultdict(lambda: {'contracts':0,'allocations':0,'usd':Decimal(0),'india_allocations':0,'india_usd':Decimal(0)})
 with zipfile.ZipFile(stage) as z:
  for line in z.open('deployment_ready/contract_awards.jsonl'):
   d=json.loads(line)
   if d['_id'] not in ids:continue
   assert d['fiscal_year'] in (2024,2025,2026) and d['procurement_category']=='Works' and d['in_analysis_scope']
   assert amount(d['contract_value_usd'])==totals[d['_id']]
   assert len(d['supplier_allocations'])==d['supplier_count']==len(records[d['_id']])
   y=years[d['fiscal_year']];y['contracts']+=1;y['allocations']+=d['supplier_count'];y['usd']+=amount(d['contract_value_usd'])
   for a in d['supplier_allocations']:
    k=(d['_id'],a['supplier_id']);assert k not in keys;keys.add(k);r=raw[k]; v=amount(a['supplier_contract_amount_usd'])
    assert v==Decimal(r['Supplier Contract Amount (USD)']);assert d['project_id']==r['Project ID'].strip();assert a['supplier_country_code']==clean(r['Supplier Country / Economy Code']);assert a['supplier_country']==clean(r['Supplier Country / Economy']);assert d['borrower_country']==r['Borrower Country / Economy'].strip();assert d['contract_signing_date']['$date'][:10]==datetime.strptime(r['Contract Signing Date'],'%m/%d/%Y').date().isoformat();assert a['is_zero_value']==(v==0);assert a['unknown_supplier_id']==(a['supplier_id']=='0')
    observed[a['supplier_id']].add((clean(r['Supplier']),a['supplier_country'],a['supplier_country_code']))
    if a['supplier_country_code']=='IN':expected_india[k]=v;y['india_allocations']+=1;y['india_usd']+=v
   assert sum((amount(a['supplier_contract_amount_usd']) for a in d['supplier_allocations']),Decimal(0))==amount(d['contract_value_usd'])
   selected.append(d)
  assert keys==set(raw) and {d['_id'] for d in selected}==ids
  data['contract_awards']=selected
  pids={d['project_id'] for d in selected}
  data['projects']=[d for line in z.open('deployment_ready/projects.jsonl') if (d:=json.loads(line))['_id'] in pids]
  prior_sids={d['_id'] for line in z.open('deployment_ready/suppliers.jsonl') if (d:=json.loads(line))['_id'] in observed}
  assert prior_sids==set(observed)
 data['suppliers']=[]
 for sid,obs in sorted(observed.items()):
  data['suppliers'].append({'_id':sid,'observations':[dict(zip(('name','country','country_code'),o)) for o in sorted(obs,key=lambda o:tuple(x or '' for x in o))],'name_conflict':len({o[0] for o in obs if o[0] is not None})>1,'country_code_conflict':len({o[2] for o in obs if o[2] is not None})>1,'unknown_supplier_id':sid=='0'})
 actual_india={}
 with india_file.open(encoding='utf-8-sig',newline='') as f:
  for r in csv.DictReader(f):
   if r['wb_contract_number'].strip() in ids:
    k=(r['wb_contract_number'].strip(),r['supplier_id'].strip());assert k not in actual_india;actual_india[k]=Decimal(r['supplier_contract_amount_usd'])
 assert expected_india==actual_india
 w=openpyxl.load_workbook(workbook,read_only=True,data_only=True);project_rows={};sector_rows=defaultdict(set)
 for r in w['World Bank Projects'].values:
  if r[0] in pids:assert r[0] not in project_rows;project_rows[r[0]]=r
 for r in w['Sectors'].values:
  if r[0] in pids:sector_rows[r[0]].add((clean(r[1]),clean(r[2]),Decimal(str(r[3]))))
 w.close();assert set(project_rows)==pids
 for d in data['projects']:
  r=project_rows[d['_id']];assert (d['project_name'],d['region'],d['country'],d['project_status'])==tuple(clean(r[i]) for i in (5,1,2,3));assert {(s['major_sector'],s['sector'],amount(s['sector_percent'])) for s in d['sectors']}==sector_rows[d['_id']]
 assert {d['_id'] for d in data['projects']}==pids
 report={'status':'LOCAL_VALIDATION_PASS','scope':'All Works contracts FY2024–FY2026 with whole-contract allocated value >= USD 100,000; no geography filter; all supplier allocations retained','collections':{},'allocations':len(keys),'india_allocations':len(actual_india),'global_usd':str(sum(totals[k] for k in ids)),'india_usd':str(sum(actual_india.values())),'global_discrepancy_usd':'0.00','india_discrepancy_usd':'0.00','orphan_projects':0,'orphan_suppliers':0,'yearly':years,'unknown_supplier_allocations':sum(a['unknown_supplier_id'] for d in selected for a in d['supplier_allocations']),'unknown_country_allocations':sum(a['supplier_country_code'] is None for d in selected for a in d['supplier_allocations']),'borrower_labels':len({d['borrower_country'] for d in selected}),'target_size_contracts':sum(1000000<=amount(d['contract_value_usd'])<=20000000 for d in selected),'source_sha256':{p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in (global_file,india_file,workbook,stage)}}
 for name,docs in data.items():
  assert len({d['_id'] for d in docs})==len(docs)
  for d in docs:validate(d,schemas[name],name)
  path=out/(name+'.json');path.write_text('[\n'+',\n'.join(json.dumps(d,ensure_ascii=False,separators=(',',':')) for d in docs)+'\n]\n',encoding='utf-8');assert json.loads(path.read_text(encoding='utf-8'))==docs
  report['collections'][name]={'documents':len(docs),'estimated_bson_bytes':sum(map(bson_size,docs)),'file_bytes':path.stat().st_size}
 (out/'validation_report.json').write_text(json.dumps(report,indent=2,default=str));(out/'schema_validators.json').write_text(json.dumps({k:{'$jsonSchema':v} for k,v in schemas.items()},indent=2));print(json.dumps(report,indent=2,default=str))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);a=p.parse_args();main(a.source_dir,a.out_dir)
