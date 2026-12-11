from decimal import Decimal
from services.analytics import load_snapshot,build_match,offline
from services.supplier_intelligence import *
ROWS=load_snapshot()
def run(q):
    o=offline(ROWS,q);return validate_suppliers(offline_suppliers(ROWS,q),o['overview'][0]['value'] if o['overview'] else 0,o['suppliers'][0]['india'] if o['suppliers'] else 0)
def test_full():
    r=run(build_match([2024,2025,2026]));assert len(r['competition'])==133;assert r['quality'][0]['unknownRows']==48;assert r['quality'][0]['unknown']==Decimal('992810686.68');t=next(x for x in r['competition'] if x['_id']['code']=='TR');assert round(t['hhi'],2)==Decimal('109.21');assert round(t['cr5'],2)==Decimal('14.03')
def test_filtered():
    r=run(build_match([2026],market='Ethiopia',target=True));x=r['competition'][0];assert x['knownSuppliers']==42;assert round(x['hhi'],2)==Decimal('466.18');assert round(x['cr5'],2)==Decimal('38.58');assert r['split'][0]['contracts']==2;assert r['split'][0]['value']==Decimal('25192619.22')
def test_split():
    r=run(build_match([2024,2025,2026]));s={x['_id']:x for x in r['split']};assert s['India']['value']==Decimal('1447503218.62');assert s['Other borrower labels']['value']==Decimal('888372631.46');assert s['India']['contracts']==507;assert s['Other borrower labels']['allocations']==34
def test_annual():
    r=run(build_match([2024,2025,2026]));assert [x['india'] for x in r['annual']]==list(map(Decimal,['944312075.70','549648580.85','841915193.53']))
def test_empty_supplier():assert run(build_match([2026],market='nonexistent'))['competition']==[]
def test_pipeline_structure():
    q=build_match([2026]);p=supplier_pipeline(q);assert p[0]=={'$match':q};assert p[1]=={'$unwind':'$supplier_allocations'};assert set(p[2]['$facet'])=={'competition','markets','annual','split','quality'}
def test_unknown_identity():
    q=build_match([2026]);d={'_id':'x','in_analysis_scope':True,'procurement_category':'Works','fiscal_year':2026,'contract_value_usd':100000,'borrower_country':'Test','borrower_country_code':'TT','supplier_allocations':[{'supplier_id':'a','unknown_supplier_id':False,'supplier_country_code':'IN','supplier_contract_amount_usd':50000},{'supplier_id':'0','unknown_supplier_id':True,'supplier_country_code':None,'supplier_contract_amount_usd':50000}]};x=validate_suppliers(offline_suppliers([d],q),100000,50000)['competition'][0];assert x['coverage']==50 and x['hhi']==10000 and x['cr5']==100
