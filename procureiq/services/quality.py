from .analytics import as_decimal
from decimal import Decimal
Q={'in_analysis_scope':True}
def quality_pipeline():
    return [{'$match':Q},{'$group':{'_id':None,'Contracts':{'$sum':1},'Missing borrower codes':{'$sum':{'$cond':[{'$eq':['$borrower_country_code',None]},1,0]}},'Missing practice':{'$sum':{'$cond':[{'$eq':['$project_global_practice',None]},1,0]}},'Allocation mismatches':{'$sum':{'$cond':[{'$eq':['$contract_value_usd',{'$sum':'$supplier_allocations.supplier_contract_amount_usd'}]},0,1]}}}}]
def offline_quality(rows):
    return {'Contracts':len(rows),'Missing borrower codes':sum(d.get('borrower_country_code') is None for d in rows),'Missing practice':sum(d.get('project_global_practice') is None for d in rows),'Allocation mismatches':sum(as_decimal(d['contract_value_usd'])!=sum((as_decimal(a['supplier_contract_amount_usd']) for a in d['supplier_allocations']),Decimal(0)) for d in rows)}
