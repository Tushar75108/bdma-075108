from services.analytics import *
from services.commercial import *
from services.strategy import *
from services.quality import *
ROWS=load_snapshot()
def test_commercial_full():
 q=build_match([2024,2025,2026]);r=validate_commercial(offline_commercial(ROWS,q),offline(ROWS,q)['overview'][0]);assert [x['contracts'] for x in r['sizes']]==[6865,1809,3082,684,412,200,79,29];assert r['methods'][0]['targetContracts']==3817
 def_unused=0
def test_commercial_filtered():
 q=build_match([2026],market='Ethiopia',target=True);r=validate_commercial(offline_commercial(ROWS,q),offline(ROWS,q)['overview'][0]);assert [x['contracts'] for x in r['sizes']]==[28,4,6]
def test_strategy():
 r=metrics(offline_strategy(ROWS));assert len(r)==113;assert sum(x['eligible'] for x in r)==30;t=rank(r);assert [x['_id'] for x in t[:3]]==['ET','TZ','MZ'];assert [round(x['score'],2) for x in t[:3]]==[84.31,83.28,70.17];assert sum(x['contracts'] for x in t[:3])==497
 assert sum(x['demand'] for x in t[:3])==Decimal('2434803639.06')
def test_sensitivity():
 r=metrics(offline_strategy(ROWS));s=sensitivity(r);assert len(s)==8;assert sum('ET' in x['top'] for x in s)==8;assert sum('TZ' in x['top'] for x in s)==8;assert sum('MZ' in x['top'] for x in s)==6
 def_unused=0
def test_quality():assert offline_quality(ROWS)=={'Contracts':13160,'Missing borrower codes':556,'Missing practice':1539,'Allocation mismatches':0}
def test_pipeline_structure():assert strategy_pipeline()[0]['$match']==Q or strategy_pipeline()[0]['$match']==build_match([2024,2025,2026],target=True);assert '$facet' in commercial_pipeline(build_match([2026]))[1]
