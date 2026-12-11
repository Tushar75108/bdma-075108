from collections import defaultdict
from decimal import Decimal, localcontext
from .analytics import build_match, matches, as_decimal
ISO=set('AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW'.split())
WEIGHTS=(35,25,20,20)
Q=build_match([2024,2025,2026],target=True)
Z=Decimal(0)
def strategy_pipeline():
    a='$supplier_allocations.supplier_contract_amount_usd';sc='$supplier_allocations.supplier_country_code';known={'$eq':['$supplier_allocations.unknown_supplier_id',False]};country={'$in':[sc,sorted(ISO)]}
    def cond(t,v=a):return {'$cond':[t,v,0]}
    return [{'$match':Q},{'$unwind':'$supplier_allocations'},{'$group':{'_id':{'code':'$borrower_country_code','supplier':'$supplier_allocations.supplier_id','known':known},'labels':{'$addToSet':'$borrower_country'},'contracts':{'$addToSet':'$_id'},'value':{'$sum':a},'countryValue':{'$sum':cond(country)},'foreign':{'$sum':cond({'$and':[country,{'$ne':[sc,'$borrower_country_code']}]})},'india':{'$sum':cond({'$eq':[sc,'IN']})}}},{'$group':{'_id':'$_id.code','labels':{'$push':'$labels'},'contractSets':{'$push':'$contracts'},'demand':{'$sum':'$value'},'knownValue':{'$sum':cond('$_id.known','$value')},'countryValue':{'$sum':'$countryValue'},'foreign':{'$sum':'$foreign'},'india':{'$sum':'$india'},'squares':{'$sum':cond('$_id.known',{'$multiply':['$value','$value']})}}},{'$set':{'contracts':{'$size':{'$reduce':{'input':'$contractSets','initialValue':[],'in':{'$setUnion':['$$value','$$this']}}}},'labels':{'$reduce':{'input':'$labels','initialValue':[],'in':{'$setUnion':['$$value','$$this']}}}}},{'$unset':'contractSets'}]
def offline_strategy(rows):
    groups=defaultdict(lambda:dict(labels=set(),contracts=set(),demand=Z,knownValue=Z,countryValue=Z,foreign=Z,india=Z,suppliers=defaultdict(Decimal)))
    for d in rows:
        if not matches(d,Q):continue
        code=d.get('borrower_country_code');g=groups[code];g['labels'].add(d['borrower_country']);g['contracts'].add(d['_id'])
        for a in d['supplier_allocations']:
            v=as_decimal(a['supplier_contract_amount_usd']);sc=a.get('supplier_country_code');g['demand']+=v
            if a.get('unknown_supplier_id') is False:g['knownValue']+=v;g['suppliers'][a['supplier_id']]+=v
            if sc in ISO:
                g['countryValue']+=v
                if sc!=code:g['foreign']+=v
            if sc=='IN':g['india']+=v
    out=[]
    for code,g in groups.items():
        g['squares']=sum((v*v for v in g.pop('suppliers').values()),Z);g['contracts']=len(g['contracts']);g['labels']=sorted(g['labels']);out.append(dict(_id=code,**g))
    return out
def metrics(rows):
    out=[]
    with localcontext() as ctx:
        ctx.prec=34
        for row in rows:
            x=dict(row);d=as_decimal(x['demand']);k=as_decimal(x['knownValue']);c=as_decimal(x['countryValue']);x['demand']=d
            x.update(iso=x['_id'] in ISO and x['_id']!='IN',idCoverage=k/d if d else Z,countryCoverage=c/d if d else Z,foreignShare=as_decimal(x['foreign'])/d if d else Z,indiaShare=as_decimal(x['india'])/d if d else Z,hhi=10000*as_decimal(x['squares'])/(k*k) if k else None)
            x['eligible']=x['iso'] and x['contracts']>=30 and d>0 and x['idCoverage']>=Decimal('.95') and x['countryCoverage']>=Decimal('.95');out.append(x)
    return out
def rank(rows,weights=WEIGHTS):
    if len(weights)!=4 or min(weights)<0 or sum(weights)<=0:raise ValueError('Invalid weights')
    e=[dict(x) for x in rows if x['eligible']];n=len(e)
    for field,reverse,key in [('demand',False,'D'),('foreignShare',False,'F'),('indiaShare',False,'I'),('hhi',True,'C')]:
        for x in e:
            less=sum((y[field]>x[field] if reverse else y[field]<x[field]) for y in e);ties=sum(y[field]==x[field] for y in e);x[key]=100*(less+(ties-1)/2)/(n-1) if n>1 else 50
    for x in e:x['score']=sum(x[k]*w for k,w in zip('DFIC',weights))/sum(weights)
    return sorted(e,key=lambda x:(-x['score'],-x['demand'],x['_id']))
def sensitivity(rows,weights=WEIGHTS):
    out=[]
    for i,name in enumerate(['Demand','Foreign','Indian','Diversification']):
        for delta in [-10,10]:
            w=list(weights);w[i]=max(0,w[i]+delta);r=rank(rows,w);out.append({'scenario':f'{name} {delta:+d}','weights':w,'top':[x['_id'] for x in r[:3]]})
    return out
