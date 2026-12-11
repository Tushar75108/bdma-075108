"""ProcureIQ phase 2: read-only sources, cleaned CSV and MongoDB Extended JSON staging.
Run: python 02_clean_transform.py --raw-dir /path/to/raw --out-dir /path/to/output
Dependencies: pandas, numpy. No database connection. Extended JSON is import-ready;
strict final server schema and import are deliberately deferred to later milestones.
"""
import argparse, csv, hashlib, itertools, json, re
from pathlib import Path
from decimal import Decimal
import pandas as pd
from source_reader import locate, read_csv, read_workbook, money, KEY, AMT

D0=Decimal(0)

def require(condition, message):
    if not condition: raise ValueError(message)

def checksum(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def clean_text(df):
    return df.apply(lambda s:s.str.strip())

def total(df):
    return sum((money(x) for x in df[AMT]),D0)

def edate(v):
    return {'$date':v+'T00:00:00Z'} if v else None

def edec(v):
    return {'$numberDecimal':format(money(v),'f')} if v else None

def nullable(v): return v if v!='' else None

def write_json(f,obj):
    f.write(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')

def recs(df): return df.to_dict('records')

def run(raw,out):
    out.mkdir(parents=True,exist_ok=True)
    clean=out/'cleaned'; docs=out/'mongodb_ready'; reports=out/'reports'
    for p in (clean,docs,reports):p.mkdir(exist_ok=True)
    paths=[locate(raw,'*since_fy_2020*.csv'),locate(raw,'*with_indian_suppliers*.csv'),locate(raw,'all.xlsx')]
    before={p.name:checksum(p) for p in paths}; logs=[]; checks=[]
    def log(dataset,action,count,detail):logs.append([dataset,action,int(count),detail])
    def check(name,expected,actual):
        passed=expected==actual;checks.append([name,str(expected),str(actual),'PASS' if passed else 'FAIL']);require(passed,name)
    rawg,rawi=map(read_csv,paths[:2]); sheets=dict(read_workbook(paths[2]));
    def awards(df,name,fmt):
        d=clean_text(df);log(name,'trimmed cells',(d!=df).sum().sum(),'Leading/trailing whitespace removed; original source unchanged.')
        require(not d[KEY+['project_id']].eq('').any().any(),name+' blank key')
        check(name+' exact duplicate rows',0,int(d.duplicated().sum()));check(name+' duplicate allocation keys',0,int(d.duplicated(KEY).sum()))
        for col in ['contract_signing_date','as_of_date']:
            dates=pd.to_datetime(d[col],format=fmt,errors='coerce');check(name+' invalid '+col,0,int(dates.isna().sum()));d[col]=dates.dt.strftime('%Y-%m-%d')
        dt=pd.to_datetime(d.contract_signing_date);fy=pd.to_numeric(d.fiscal_year,errors='coerce');check(name+' fiscal year mismatch',0,int((fy!=dt.dt.year+(dt.dt.month>=7).astype(int)).sum()));d['fiscal_year']=fy.astype(int).astype(str)
        if 'contract_signed_calendar_year' in d:check(name+' calendar year mismatch',0,int((pd.to_numeric(d.contract_signed_calendar_year,errors='coerce')!=dt.dt.year).sum()))
        vals=d[AMT].map(money);check(name+' invalid amounts',0,int(vals.isna().sum()));check(name+' negative amounts',0,int(vals.map(lambda x:x<0).sum()));d[AMT]=vals.map(lambda x:format(x,'f'))
        d['is_zero_value']=vals.map(lambda x:x==0);d['in_analysis_scope']=fy.between(2020,2026)
        log(name,'zero amounts retained',d.is_zero_value.sum(),'Flagged, not converted or removed.');log(name,'outside complete FY scope',(~d.in_analysis_scope).sum(),'Retained; exclude from full-year comparisons.');log(name,'missing practice retained',d.project_global_practice.eq('').sum(),'No sector-to-practice imputation.');log(name,'missing borrower code retained',d.borrower_country_code.eq('').sum(),'Regional and other labels not mapped by guess.');log(name,'missing supplier country code retained',d.supplier_country_code.eq('').sum(),'No historical nationality imputation.')
        for c in d.select_dtypes(include='object'):log(name,'blank to null in JSON: '+c,d[c].eq('').sum(),'CSV blank preserved; JSON null for blank values.')
        check(name+' row count retained',len(df),len(d));check(name+' exact USD retained',total(df),total(d));d.to_csv(clean/(name+'.csv'),index=False);return d
    g=awards(rawg,'global_awards','%m/%d/%Y');i=awards(rawi,'indian_awards','%Y-%m-%d');
    subset=g[g.supplier_country_code.eq('IN')].copy(); common=sorted(set(g)&set(i)-set(KEY)); j=subset.merge(i,on=KEY,how='outer',suffixes=('_g','_i'),indicator=True,validate='one_to_one');check('India unmatched keys',0,int(j._merge.ne('both').sum()))
    for c in common:
        if c in KEY:continue
        a,b=j[c+'_g'],j[c+'_i']; mismatch=(a.map(money)!=b.map(money)) if c==AMT else (a!=b);check('India shared field '+c,0,int(mismatch.sum()))
    check('India exact USD difference',D0,total(subset)-total(i))
    cleaned_sheets={}; keynames={'Financers':'project'}
    for name,df in sheets.items():
        d=clean_text(df);dup=int(d.duplicated().sum());d=d.drop_duplicates().copy();log(name,'duplicate rows removed',dup,'Exact duplicates after edge-whitespace normalization; retain first.');log(name,'trimmed cells',(clean_text(df)!=df).sum().sum(),'Leading/trailing whitespace removed.');check(name+' row accounting',len(df),len(d)+dup);cleaned_sheets[name]=d;d.to_csv(clean/(re.sub(r'[^a-z0-9]+','_',name.lower())+'.csv'),index=False)
    proj=cleaned_sheets['World Bank Projects'];check('project ID duplicate count',0,int(proj.project_id.duplicated().sum()));check('project ID blanks',0,int(proj.project_id.eq('').sum()));pids=set(proj.project_id)
    for name,d in [('global_awards',g),('indian_awards',i),*cleaned_sheets.items()]:
        key=keynames.get(name,'project_id');check(name+' orphan projects',0,int((~d[key].isin(pids)).sum()))
    # Supplier dimension: preserve observed name/country pairings and flag ambiguity, never choose a canonical identity.
    obs=g[['supplier_id','supplier','supplier_country','supplier_country_code']].drop_duplicates().sort_values(['supplier_id','supplier','supplier_country_code']);
    supplier_count=0;name_conf=0;country_conf=0; supplier_ids=set()
    with (docs/'suppliers.jsonl').open('w',encoding='utf-8') as f, (reports/'supplier_identity_exceptions.csv').open('w',encoding='utf-8',newline='') as ex:
        w=csv.writer(ex);w.writerow(['supplier_id','distinct_nonblank_names','distinct_nonblank_country_codes','observations_json'])
        for sid,rows in itertools.groupby(obs.itertuples(index=False,name=None),key=lambda r:r[0]):
            entries=[{'name':nullable(n),'country':nullable(c),'country_code':nullable(k)} for _,n,c,k in rows]; names=sorted({x['name'] for x in entries if x['name']}); codes=sorted({x['country_code'] for x in entries if x['country_code']}); nc=len(names)>1;cc=len(codes)>1;name_conf+=nc;country_conf+=cc
            obj={'_id':sid,'supplier_id':sid,'observed_names':names,'observed_country_codes':codes,'observations':entries,'name_conflict':nc,'country_code_conflict':cc};write_json(f,obj);supplier_count+=1;supplier_ids.add(sid)
            if nc or cc or not codes:w.writerow([sid,len(names),len(codes),json.dumps(entries,ensure_ascii=False)])
    check('supplier dimension count',g.supplier_id.nunique(),supplier_count);log('suppliers','IDs with multiple nonblank names',name_conf,'Retained all observed names.');log('suppliers','IDs with multiple nonblank country codes',country_conf,'Retained award-level registration; no canonical country assigned.')
    # Project documents contain only referenced projects, bounded child arrays; full cleaned sheets retained separately.
    relevant=set(g.project_id); project_count=0; child_counts={}; children={}
    for sheet,field in [('Themes','themes'),('Sectors','sectors'),('GEO Locations','geo_locations'),('Financers','financers')]:
        d=cleaned_sheets[sheet]; k=keynames.get(sheet,'project_id'); selected=d[d[k].isin(relevant)];child_counts[field]=len(selected);mapping={}
        for pid,group in selected.groupby(k,sort=False):mapping[pid]=[{a:nullable(b) for a,b in r.items() if a!=k} for r in recs(group)]
        children[field]=mapping;log(sheet,'rows included in referenced project documents',len(selected),'Other projects remain in cleaned CSV; child attributes retained as source text pending unit/type decisions.')
    with (docs/'projects.jsonl').open('w',encoding='utf-8') as f:
        for r in recs(proj[proj.project_id.isin(relevant)]):
            pid=r['project_id'];obj={'_id':pid,**{k:nullable(v) for k,v in r.items()},**{k:v.get(pid,[]) for k,v in children.items()}};write_json(f,obj);project_count+=1
    check('referenced project document count',len(relevant),project_count)
    # Group by verified contract key. Contract attributes which vary are retained on every allocation;
    # common contract attributes are promoted only if identical across the group.
    contract_fields=['project_id','project_name','project_global_practice','region','borrower_country','borrower_country_code','procurement_category','procurement_method','contract_description','borrower_contract_reference_number','contract_signing_date','fiscal_year','contract_signed_calendar_year','review_type','as_of_date','in_analysis_scope']
    columns=list(g.columns);contract_count=0;allocation_count=0;grouped_total=D0; conflicts=[];max_alloc=0
    def value(k,v):
        if k in ('contract_signing_date','as_of_date'):return edate(v)
        if k in ('fiscal_year','contract_signed_calendar_year'):return int(v)
        if k in ('in_analysis_scope','is_zero_value'):return bool(v)
        return nullable(v)
    with (docs/'contract_awards.jsonl').open('w',encoding='utf-8') as f:
        for cid,rows in itertools.groupby(g.sort_values('wb_contract_number',kind='stable').itertuples(index=False,name=None),key=lambda r:r[columns.index('wb_contract_number')]):
            records=[dict(zip(columns,r)) for r in rows];common={};vary=[]
            for k in contract_fields:
                if k not in records[0]:continue
                if all(r[k]==records[0][k] for r in records):common[k]=value(k,records[0][k])
                else:vary.append(k)
            require('project_id' in common,'contract spans projects: '+cid)
            if vary:conflicts.append([cid,len(records),';'.join(vary)])
            allocations=[];amt=D0
            for r in records:
                require(r['supplier_id'] in supplier_ids,'orphan supplier');a={k:value(k,r[k]) for k in ['supplier_id','supplier','supplier_country','supplier_country_code','is_zero_value']+vary};a[AMT]=edec(r[AMT]);allocations.append(a);amt+=money(r[AMT])
            obj={'_id':cid,'wb_contract_number':cid,**common,'contract_attribute_conflicts':vary,'supplier_allocations':allocations,'supplier_count':len(allocations),'contract_value_usd':{'$numberDecimal':format(amt,'f')}};write_json(f,obj);contract_count+=1;allocation_count+=len(allocations);grouped_total+=amt;max_alloc=max(max_alloc,len(allocations))
    pd.DataFrame(conflicts,columns=['wb_contract_number','allocation_count','varying_contract_fields']).to_csv(reports/'contract_attribute_conflicts.csv',index=False)
    check('contract documents',g.wb_contract_number.nunique(),contract_count);check('embedded allocation count',len(g),allocation_count);check('grouped contract exact USD',total(g),grouped_total);log('contracts','contracts with conflicting contract fields',len(conflicts),'Conflicting fields remain allocation-level, not arbitrarily resolved.');log('contracts','maximum allocations per contract',max_alloc,'Observed array size.')
    # Independent serialized-file readback: totals, IDs, relationships and extended JSON numeric/date representations.
    def readlines(p):
        with p.open(encoding='utf-8') as f:
            for line in f:yield json.loads(line)
    pset=set();sset=set();contract_ids=set(); readtotal=D0;readindia=D0;scope_total=D0;scope_india=D0;readalloc=0;india_count=0;scope_count=0;scope_india_count=0;max_bytes={}
    for name,target in [('projects',pset),('suppliers',sset)]:
        for r in readlines(docs/(name+'.jsonl')):
            require(r['_id'] not in target,'duplicate serialized '+name);target.add(r['_id'])
    for r in readlines(docs/'contract_awards.jsonl'):
        require(r['_id'] not in contract_ids,'duplicate serialized contract');contract_ids.add(r['_id']);require(r['project_id'] in pset,'serialized orphan project');at=D0;seen=set()
        for a in r['supplier_allocations']:
            sid=a['supplier_id'];require(sid in sset and sid not in seen,'serialized orphan/duplicate supplier');seen.add(sid);v=Decimal(a[AMT]['$numberDecimal']);require(v.is_finite() and v>=0,'invalid serialized amount');at+=v;readalloc+=1;isin=a['supplier_country_code']=='IN';scope=a.get('in_analysis_scope',r.get('in_analysis_scope'));dt=a.get('contract_signing_date',r.get('contract_signing_date'));require(isinstance(dt,dict) and '$date' in dt,'invalid serialized signing date');
            if isin:readindia+=v;india_count+=1
            if scope:scope_total+=v;scope_count+=1
            if scope and isin:scope_india+=v;scope_india_count+=1
        require(at==Decimal(r['contract_value_usd']['$numberDecimal']),'serialized contract total mismatch');readtotal+=at
    check('serialized contracts',contract_count,len(contract_ids));check('serialized suppliers',supplier_count,len(sset));check('serialized projects',project_count,len(pset));check('serialized allocations',len(g),readalloc);check('serialized global USD',total(g),readtotal);check('serialized India USD',total(i),readindia);check('serialized India rows',len(i),india_count);check('serialized scope rows',int(g.in_analysis_scope.sum()),scope_count);check('serialized scope USD',total(g[g.in_analysis_scope]),scope_total);check('serialized India scope rows',int(i.in_analysis_scope.sum()),scope_india_count);check('serialized India scope USD',total(i[i.in_analysis_scope]),scope_india)
    for p in docs.glob('*.jsonl'):
        with p.open('rb') as f:max_bytes[p.name]=max(map(len,f),default=0)
        require(max_bytes[p.name]<16*1024*1024,'oversize JSON document; review BSON sizing')
    check('source file hashes unchanged',before,{p.name:checksum(p) for p in paths})
    pd.DataFrame(logs,columns=['dataset','action','count','decision']).to_csv(reports/'transformation_log.csv',index=False);pd.DataFrame(checks,columns=['test','expected','actual','status']).to_csv(reports/'post_cleaning_validation.csv',index=False)
    fin=[]
    for label,source,stage in [('global all years',total(rawg),readtotal),('India all years',total(rawi),readindia),('global FY2020–FY2026',total(g[g.in_analysis_scope]),scope_total),('India FY2020–FY2026',total(i[i.in_analysis_scope]),scope_india)]:fin.append([label,str(source),str(stage),str(stage-source)])
    pd.DataFrame(fin,columns=['scope','source_usd','serialized_usd','difference_usd']).to_csv(reports/'post_cleaning_financial_reconciliation.csv',index=False)
    summary={'global_rows':len(g),'india_rows':len(i),'contracts':contract_count,'suppliers':supplier_count,'projects':project_count,'scope_rows':scope_count,'scope_india_rows':scope_india_count,'global_usd':str(readtotal),'india_usd':str(readindia),'scope_usd':str(scope_total),'scope_india_usd':str(scope_india),'supplier_name_conflicts':name_conf,'supplier_country_conflicts':country_conf,'contract_conflicts':len(conflicts),'max_allocations':max_alloc,'validation_checks':len(checks),'max_json_line_bytes':max_bytes,'child_counts':child_counts,'source_sha256':before,'cleaned_sheet_counts':{k:len(v) for k,v in cleaned_sheets.items()}}
    (reports/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--raw-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);args=p.parse_args();run(args.raw_dir,args.out_dir)
