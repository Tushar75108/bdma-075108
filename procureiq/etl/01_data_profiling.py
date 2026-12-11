"""Read-only ProcureIQ raw-data audit. Python 3.10+, pandas, numpy.
Run: python 01_data_profiling.py --raw-dir /path/to/raw --out-dir /path/to/reports
No database access or source modifications. XLSX read directly as OOXML to retain source text.
"""
import argparse, re, hashlib, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal, InvalidOperation
import pandas as pd
import numpy as np

NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
KEY=['wb_contract_number','supplier_id']
AMT='supplier_contract_amount_usd'

def norm(s):
    return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')

def locate(root, pattern):
    paths=sorted(root.glob(pattern))
    if len(paths)!=1: raise ValueError(f'Expected one {pattern}, found {paths}')
    return paths[0]

def read_csv(path):
    d=pd.read_csv(path,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    d.columns=[norm(c).replace('_country_economy','_country') for c in d.columns]
    return d

def read_workbook(path):
    with zipfile.ZipFile(path) as z:
        ss=[''.join(t.text or '' for t in a.iter(NS+'t')) for a in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        names=[a.get('name') for a in ET.fromstring(z.read('xl/workbook.xml')).iter(NS+'sheet')]
        for i,name in enumerate(names,1):
            rows=[]; headers=None
            with z.open(f'xl/worksheets/sheet{i}.xml') as f:
                for _,r in ET.iterparse(f,events=['end']):
                    if r.tag!=NS+'row': continue
                    rn=int(r.get('r')); cells={}
                    for c in r:
                        v=c.find(NS+'v'); val=v.text if v is not None else ''
                        if c.get('t')=='s' and val: val=ss[int(val)]
                        elif c.get('t')=='inlineStr': val=''.join(t.text or '' for t in c.iter(NS+'t'))
                        col=0
                        for ch in re.match(r'[A-Z]+',c.get('r')).group(): col=col*26+ord(ch)-64
                        cells[col-1]=val or ''
                    if rn==2: headers=[cells.get(j,'') for j in range(max(cells)+1)]
                    elif rn>(3 if i==1 else 2) and any(cells.values()): rows.append([cells.get(j,'') for j in range(len(headers))])
                    r.clear()
            d=pd.DataFrame(rows,columns=[norm(c) for c in headers]); yield name,d

def missing(s): return s.str.strip().eq('')
def money(s):
    try:
        x=Decimal(s.strip().replace(',','')); return x if x.is_finite() else None
    except (InvalidOperation,ValueError): return None

def md_table(df):
    return '| '+' | '.join(map(str,df.columns))+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in row)+' |' for row in df.itertuples(index=False,name=None))

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--raw-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True); a=p.parse_args(); out=a.out_dir;out.mkdir(parents=True,exist_ok=True)
    paths=[locate(a.raw_dir,'*since_fy_2020*.csv'),locate(a.raw_dir,'*with_indian_suppliers*.csv'),locate(a.raw_dir,'all.xlsx')]
    g,i=map(read_csv,paths[:2]); sheets=dict(read_workbook(paths[2])); proj=sheets['World Bank Projects']; frames={'global_awards':g,'indian_awards':i,**sheets}; miss=[]; dictionary=[]; summaries=[]; rel=[]; fin=[]; details=[]
    def check(dataset,metric,value,denom=None): rel.append(dict(dataset=dataset,metric=metric,value=value,denominator=denom,percentage=round(value/denom*100,6) if denom else None))
    def financial(metric,global_value,indian_value=None): fin.append(dict(metric=metric,global_value=str(global_value),indian_value='' if indian_value is None else str(indian_value),difference='' if indian_value is None else str(global_value-indian_value)))
    descriptions={'as_of_date':'Source snapshot date','fiscal_year':'World Bank July–June fiscal year','region':'Borrower region','borrower_country':'Borrower market or regional classification','borrower_country_code':'Borrower country/economy code','project_id':'World Bank project identifier','project_name':'Project name','project_global_practice':'Global practice label(s); may contain multiple categories','procurement_category':'Procurement category','procurement_method':'Selection method','wb_contract_number':'World Bank contract identifier; can repeat across suppliers','contract_description':'Description of awarded procurement','borrower_contract_reference_number':'Borrower-side contract reference','contract_signing_date':'Contract signing date','supplier_id':'Supplier identifier, retained as text','supplier':'Supplier name','supplier_country':'Supplier registration country/economy','supplier_country_code':'Supplier country/economy code','supplier_contract_amount_usd':'Allocated award amount in USD, not disbursement or profit','review_type':'Procurement review classification','contract_signed_calendar_year':'Source signing calendar year'}
    for name,d in frames.items():
        summaries.append([name,len(d),len(d.columns),int(d.duplicated().sum())]);
        for col in d:
            s=d[col]; m=missing(s); non=s[~m]; miss.append([name,col,len(d),int(m.sum()),round(m.mean()*100,6),int(non.nunique())]);
            inferred='text / identifier' if col.endswith(('_id','_code','_number')) or col=='project' else 'numeric candidate' if len(non) and pd.to_numeric(non,errors='coerce').notna().all() else 'date candidate' if 'date' in col else 'text'
            dictionary.append([name,col,inferred,descriptions.get(col,col.replace('_',' ').capitalize()),int(m.sum()),int(non.nunique())])
    ids=set(proj.project_id)-{''};check('World Bank Projects','duplicate nonblank project IDs',int(proj.loc[~missing(proj.project_id),'project_id'].duplicated().sum()));check('World Bank Projects','blank project IDs',int(missing(proj.project_id).sum()),len(proj))
    for name,d in frames.items():
        if name=='World Bank Projects':continue
        col='project' if name=='Financers' else 'project_id'; s=d[col];check(name,'rows matching project master',int(s.isin(ids).sum()),len(d));check(name,'nonblank orphan project rows',int((~missing(s)&~s.isin(ids)).sum()),len(d));check(name,'blank project ID rows',int(missing(s).sum()),len(d))
    amounts={}; dates={}
    for name,d in [('global_awards',g),('indian_awards',i)]:
        for k in KEY+['project_id']:
            check(name,f'distinct nonblank {k}',int(d.loc[~missing(d[k]),k].nunique()));check(name,f'blank {k}',int(missing(d[k]).sum()),len(d))
        check(name,'duplicate contract-supplier keys (extra rows)',int(d.duplicated(KEY).sum()),len(d));check(name,'contracts with multiple distinct suppliers',int((d.groupby(KEY[0])[KEY[1]].nunique()>1).sum()));check(name,'supplier IDs with multiple nonblank names',int((d.loc[~missing(d.supplier)].groupby('supplier_id').supplier.nunique()>1).sum()));check(name,'supplier IDs with multiple nonblank country codes',int((d.loc[~missing(d.supplier_country_code)].groupby('supplier_id').supplier_country_code.nunique()>1).sum()));check(name,'contracts spanning multiple projects',int((d.groupby(KEY[0]).project_id.nunique()>1).sum()))
        vals=d[AMT].map(money);amounts[name]=vals; valid=vals.notna();check(name,'invalid or missing monetary amounts',int((~valid).sum()),len(d));check(name,'negative monetary amounts',int(vals[valid].map(lambda x:x<0).sum()),len(d));check(name,'zero monetary amounts',int(vals[valid].map(lambda x:x==0).sum()),len(d));
        fmt='%m/%d/%Y' if name=='global_awards' else '%Y-%m-%d'; dt=pd.to_datetime(d.contract_signing_date,format=fmt,errors='coerce');dates[name]=dt;fy=pd.to_numeric(d.fiscal_year,errors='coerce');expected=dt.dt.year+(dt.dt.month>=7).astype(int);check(name,'invalid or missing signing dates',int(dt.isna().sum()),len(d));check(name,'fiscal year mismatches among valid dates and years',int((dt.notna()&fy.notna()&(fy!=expected)).sum()),int((dt.notna()&fy.notna()).sum()));check(name,'invalid fiscal years',int(fy.isna().sum()),len(d));check(name,'rows in FY2020–FY2026',int(fy.between(2020,2026).sum()),len(d));
        if 'contract_signed_calendar_year' in d: check(name,'calendar year mismatches',int((dt.notna()&(pd.to_numeric(d.contract_signed_calendar_year,errors='coerce')!=dt.dt.year)).sum()),len(d))
        total=sum(vals[valid],Decimal(0)); q=pd.to_numeric(d[AMT],errors='coerce');details.append((name,total,dt.min(),dt.max(),d.fiscal_year.value_counts().sort_index().to_dict(),q.quantile([.5,.95,.99,1]).to_dict()))
    mask=g.supplier_country_code.str.strip().eq('IN'); gs=g.loc[mask].copy(); ii=i.copy(); check('indian_awards','non-IN supplier rows',int((~ii.supplier_country_code.str.strip().eq('IN')).sum()),len(ii))
    # Normalize date representations and exact decimal values for reconciliation, never alter raw frames.
    for d,fmt in [(gs,'%m/%d/%Y'),(ii,'%Y-%m-%d')]:
        for c in ['as_of_date','contract_signing_date']: d[c]=pd.to_datetime(d[c],format=fmt,errors='coerce').dt.strftime('%Y-%m-%d').fillna('INVALID')
        d[AMT]=d[AMT].map(money)
    if gs.duplicated(KEY).any() or ii.duplicated(KEY).any(): raise ValueError('Nonunique reconciliation keys; inspect raw files before merging')
    joined=gs.merge(ii,on=KEY,how='outer',suffixes=('_g','_i'),indicator=True,validate='one_to_one'); matched=joined._merge.eq('both');check('reconciliation','matching keys',int(matched.sum()),len(joined));check('reconciliation','global-only keys',int(joined._merge.eq('left_only').sum()));check('reconciliation','India-only keys',int(joined._merge.eq('right_only').sum()));
    for c in sorted(set(gs.columns)&set(ii.columns)-set(KEY)):
        if c in KEY: continue
        check('reconciliation',f'field mismatches: {c}',int((joined.loc[matched,c+'_g']!=joined.loc[matched,c+'_i']).sum()),int(matched.sum()))
    for label,m1,m2 in [('all fiscal years',pd.Series(True,index=gs.index),pd.Series(True,index=ii.index)),('FY2020–FY2026',pd.to_numeric(gs.fiscal_year).between(2020,2026),pd.to_numeric(ii.fiscal_year).between(2020,2026))]:
        financial(label+' allocation rows',int(m1.sum()),int(m2.sum()));financial(label+' allocated USD',sum((v for v in gs.loc[m1,AMT] if v is not None),Decimal(0)),sum((v for v in ii.loc[m2,AMT] if v is not None),Decimal(0)))
    for name,total,*_ in details: financial(name+' total allocated USD',total)
    missing_df=pd.DataFrame(miss,columns=['dataset','column','rows','blank_count','blank_pct','distinct_nonblank']);missing_df.to_csv(out/'missing_values_report.csv',index=False)
    rel_df=pd.DataFrame(rel);rel_df.to_csv(out/'relationship_validation.csv',index=False);fin_df=pd.DataFrame(fin);fin_df.to_csv(out/'financial_reconciliation.csv',index=False)
    dict_df=pd.DataFrame(dictionary,columns=['dataset','normalized_field','observed_type_candidate','business_description','blank_count','distinct_nonblank']);(out/'data_dictionary.md').write_text('# ProcureIQ | Source data dictionary\n\nRaw headings normalized to snake case; types are observed candidates, not approved schema. Empty/whitespace values counted as missing. Workbook auxiliary field descriptions are literal label interpretations.\n\n'+ '\n\n'.join('## '+name+'\n\n'+md_table(dict_df[dict_df.dataset==name].drop(columns='dataset')) for name in frames)+'\n',encoding='utf-8')
    summary=pd.DataFrame(summaries,columns=['Dataset','Rows','Columns','Exact duplicate rows (extra)']); report=['# ProcureIQ | Phase 1 raw data quality audit','**Status:** Profiling complete; cleaning and database import not performed.','## Provenance and reproducibility',*['- `'+x.name+'` — '+str(x.stat().st_size)+' bytes; SHA-256 `'+hashlib.sha256(x.read_bytes()).hexdigest()+'`' for x in paths],'Blank means empty or whitespace-only; textual sentinel values are not automatically null. Exact duplicates compare raw cell text. Workbook title/header rows excluded; project master has an extra machine-header row. Monetary totals use Decimal, with no rounding before summation. IDs kept as strings.','## Dataset dimensions',md_table(summary),'## Award coverage and amounts']
    for name,total,lo,hi,fy,q in details: report.extend([f'### {name}',f'Allocated USD total: **{total:,.2f}**. Signing date range: {lo} to {hi}.',md_table(pd.DataFrame(list(fy.items()),columns=['Fiscal year','Rows'])), 'Numeric amount quantiles (USD; approximate floating-point quantiles, not totals): '+str(q)])
    report.extend(['## Missing values (nonzero only)',md_table(missing_df[missing_df.blank_count>0]),'## Relationship and integrity tests',md_table(rel_df.fillna('')),'## Financial reconciliation',md_table(fin_df),'## Decisions for Hour 2 (not executed)','- Keep Indian awards as reconciliation evidence; never append to global awards.\n- Restrict full-year comparison to FY2020–FY2026; preserve FY2027 in raw data.\n- Investigate blank practice labels, country codes, zero values, ID/name conflicts and fiscal-date exceptions before cleaning.\n- Do not treat project funding as award value or sum project-level amounts across joined award rows.\n- Auxiliary sheets may have multiple rows per project; aggregate or embed separately before joining to prevent multiplication.\n- Exact row counts are snapshot-specific. No Atlas operations or source edits occurred.\n- This audit tests data integrity, not legal supplier identity, true bid success, or completeness of World Bank reporting.'])
    (out/'data_quality_report.md').write_text('\n\n'.join(report)+'\n',encoding='utf-8');print(summary.to_string(index=False));print(rel_df.to_string(index=False));print(fin_df.to_string(index=False));print('Reports written:',out)
if __name__=='__main__': main()
