from decimal import Decimal
from services.analytics import *
ROWS=load_snapshot()
def test_baseline():
 r=validate(offline(ROWS,build_match([2024,2025,2026])));o=r['overview'][0];assert (o['contracts'],o['allocations'],o['projects'],o['value'])==(13160,14331,906,Decimal('38160001785.44'));assert r['suppliers'][0]['india']==Decimal('2335875850.08');assert o['targetContracts']==4178;assert o['targetValue']==Decimal('17306195509.29');assert len(r['markets'])==133

def test_ethiopia():
 r=validate(offline(ROWS,build_match([2026],market='Ethiopia',target=True)));assert r['overview'][0]['contracts']==38;assert r['overview'][0]['value']==Decimal('184921631.78');assert r['suppliers'][0]['india']==Decimal('25192619.22')
def test_empty():assert validate(offline(ROWS,build_match([2026],market='not a market')))['overview']==[]
def test_gap():
 r=offline(ROWS,build_match([2024,2026]));assert all(x['YoY (%)'] is None for x in annual_growth(r['annual']))
def test_pipeline():
 q=build_match([2026],target=True);p=pipeline(q);assert p[0]['$match']==q;assert set(p[1]['$facet'])==set(DIMENSIONS)|{'overview','suppliers'}
def test_method_region():
 r=validate(offline(ROWS,build_match([2026],region='Eastern and Southern Africa',method='Request for Bids')));assert len(r['regions'])==len(r['methods'])==1
