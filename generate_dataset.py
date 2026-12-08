from pathlib import Path
from datetime import date, timedelta
from collections import Counter
import random, json, copy
R = random.Random(42)
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'raw_data'
OUT.mkdir(exist_ok=True)
AS_OF = date(2025,12,31)
def dt(d): return {'$date': d.isoformat()+'T00:00:00Z'}
def pick(a): return R.choice(a)
def write(path, data): path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
places=[('Delhi','Delhi'),('Mumbai','Maharashtra'),('Pune','Maharashtra'),('Jaipur','Rajasthan'),('Bengaluru','Karnataka'),('Hyderabad','Telangana'),('Lucknow','Uttar Pradesh'),('Ahmedabad','Gujarat')]
first=['Aarav','Vivaan','Aditya','Arjun','Kabir','Rohan','Rahul','Kunal','Dev','Ishaan']; female=['Ananya','Diya','Isha','Meera','Kavya','Riya','Sanya','Aditi','Neha','Tara']; last=['Sharma','Verma','Gupta','Patel','Singh','Joshi','Rao','Mehta','Shah','Yadav']
customers=[]; policies=[]; hospitals=[]; claims=[]
for i in range(1,101):
    city,state=pick(places); gender=pick(['Male','Female']); age=R.randint(21,75)
    customers.append(dict(customer_id=f'CUST{i:03}',customer_name=pick(first if gender=='Male' else female)+' '+pick(last),age=age,gender=gender,city=city,state=state,occupation=pick(['Salaried','Self-employed','Retired','Business']),annual_income=R.randrange(300000,2500001,10000),registration_date=dt(date(2022,1,1)+timedelta(days=R.randrange(730)))))
for i in range(1,121):
    start=date(2025,1,1)-timedelta(days=R.randrange(0,150)) if i<=25 else date(2025,1,1)+timedelta(days=R.randrange(0,100))
    expiry=start+timedelta(days=364); cover=pick([300000,500000,750000,1000000]); typ=pick(['Individual','Family Floater','Senior Citizen'] if i<=100 and customers[i-1]['age']>=60 else ['Individual','Family Floater'])
    policies.append(dict(policy_id=f'POL{i:03}',customer_id=f'CUST{i if i<=100 else i-100:03}',policy_type=typ,sum_insured=cover,annual_premium=round(cover*R.uniform(.018,.035)/100)*100,start_date=dt(start),expiry_date=dt(expiry),policy_status='Active' if expiry>=AS_OF else 'Expired',payment_frequency=pick(['Annual','Quarterly','Monthly'])))
for i in range(1,31):
    city,state=places[(i-1)%len(places)]
    hospitals.append(dict(hospital_id=f'HOSP{i:03}',hospital_name=f'{city} {pick(["Lotus","Sunrise","Harmony","Silver Oak"])} Hospital {i:02}',city=city,state=state,hospital_type=pick(['Private','Government','Trust']),network_status=R.choices(['Network','Non-Network'],[75,25])[0],bed_capacity=R.randrange(50,601,10)))
statuses=['Settled']*180+['Approved']*60+['Pending']*30+['Rejected']*30; R.shuffle(statuses)
treatments=[('Appendicitis','Surgical'),('Dengue','Medical'),('Fracture','Surgical'),('Pneumonia','Medical'),('Cataract','Surgical'),('Gastroenteritis','Medical')]
def parse(d): return date.fromisoformat(d['$date'][:10])
remaining={p['policy_id']:p['sum_insured'] for p in policies}
for i,status in enumerate(statuses,1):
    p=pick([p for p in policies if remaining[p['policy_id']]>=10000]); h=pick(hospitals); start=max(parse(p['start_date']),date(2025,1,1)); end=min(parse(p['expiry_date'])-timedelta(days=8),AS_OF-timedelta(days=35)); admission=start+timedelta(days=R.randint(0,(end-start).days)); days=R.randint(1,8); discharge=admission+timedelta(days=days); filed=discharge+timedelta(days=R.randint(0,5)); amount=R.randrange(10000, min(150000,p['sum_insured'])+1,1000); approved=min(amount,remaining[p['policy_id']],round(amount*R.uniform(.7,1)/100)*100) if status in ('Approved','Settled') else (0 if status=='Rejected' else None); diagnosis,treatment=pick(treatments)
    if approved: remaining[p['policy_id']]-=approved
    claims.append(dict(claim_id=f'CLM{i:03}',policy_id=p['policy_id'],hospital_id=h['hospital_id'],claim_type=pick(['Cashless','Reimbursement']) if h['network_status']=='Network' else 'Reimbursement',admission_date=dt(admission),discharge_date=dt(discharge),claim_date=dt(filed),claim_amount=amount,approved_amount=approved,claim_status=status,settlement_date=dt(filed+timedelta(days=R.randint(2,20))) if status=='Settled' else None,rejection_reason=pick(['Non-covered treatment','Incomplete documentation','Policy exclusion']) if status=='Rejected' else None,treatment_details=dict(diagnosis=diagnosis,treatment_type=treatment,hospitalization_days=days)))
data={'customers':customers,'policies':policies,'hospitals':hospitals,'claims':claims}
# Validate pristine baseline before injecting defects.
for c in claims:
    p=next(p for p in policies if p['policy_id']==c['policy_id']); assert parse(p['start_date'])<=parse(c['admission_date'])<=parse(c['discharge_date'])<=parse(p['expiry_date']); assert parse(c['claim_date'])<=AS_OF; assert c['approved_amount'] is None or 0<=c['approved_amount']<=c['claim_amount']
    if c['settlement_date']: assert parse(c['claim_date'])<=parse(c['settlement_date'])<=AS_OF
assert Counter(c['claim_status'] for c in claims)==Counter({'Settled':180,'Approved':60,'Pending':30,'Rejected':30})
raw=copy.deepcopy(data); log=[]
def change(coll, idx, field, value, issue):
    row=raw[coll][idx]; key=next(iter(row)); old=copy.deepcopy(row.get(field)); row[field]=value; log.append(dict(collection=coll,record_id=row[key],field=field,issue=issue,original=old,injected=value))
change('customers',2,'city',None,'missing city')
change('customers',7,'age',-5,'invalid age')
change('customers',13,'annual_income',str(customers[13]['annual_income']),'numeric string')
change('policies',4,'payment_frequency',' annual ','category formatting')
change('policies',9,'customer_id','CUST999','broken customer reference')
change('policies',17,'annual_premium',-1000,'negative premium')
change('hospitals',3,'network_status',' network ','category formatting')
change('hospitals',8,'bed_capacity',None,'missing capacity')
change('claims',1,'claim_amount',str(claims[1]['claim_amount']),'numeric string')
change('claims',5,'claim_amount',-5000,'negative claim amount')
change('claims',10,'claim_status',claims[10]['claim_status'].lower(),'category case')
change('claims',15,'discharge_date',dt(parse(claims[15]['admission_date'])-timedelta(days=1)),'invalid date sequence')
change('claims',20,'policy_id','POL999','broken policy reference')
change('claims',25,'hospital_id','HOSP999','broken hospital reference')
idx=next(i for i,c in enumerate(claims) if i>30 and c['claim_status']=='Settled')
change('claims',idx,'approved_amount',claims[idx]['claim_amount']+10000,'approved exceeds claimed')
for coll,idx in [('customers',0),('claims',0),('claims',2)]:
    row=copy.deepcopy(raw[coll][idx]); raw[coll].append(row); log.append(dict(collection=coll,record_id=row[next(iter(row))],issue='exact duplicate appended'))
for coll, rows in raw.items(): write(OUT/f'{coll}.json',rows)
write(ROOT/'anomaly_manifest.json',log)
write(ROOT/'generation_summary.json',dict(seed=42,as_of=AS_OF.isoformat(),baseline_counts={k:len(v) for k,v in data.items()},raw_counts={k:len(v) for k,v in raw.items()},baseline_claim_statuses=dict(Counter(statuses)),injected_anomalies=len(log)))
print('Generated', {k:len(v) for k,v in raw.items()}, 'with',len(log),'documented anomalies')
