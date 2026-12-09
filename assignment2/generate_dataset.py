"""QuickMart synthetic dataset; Python 3.9+, standard library only."""
import random,json
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter
R=random.Random(75)
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'raw_data'; OUT.mkdir(exist_ok=True)
def date(d): return {'$date':d.isoformat(timespec='seconds')+'Z'}
def dump(path,obj): path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def money(x): return round(x,2)
cities={'Delhi':['Dwarka','Rohini','Saket'],'Gurugram':['Sector 29','Sector 56','Sohna Road'],'Noida':['Sector 18','Sector 62','Sector 137'],'Bengaluru':['Indiranagar','Whitefield','HSR Layout']}
segments=['Budget','Convenience','Premium']
customers=[]; stores=[]; products=[]; orders=[]; deliveries=[]
for i in range(300):
 city=list(cities)[i%4]; seg=R.choices(segments,[45,40,15])[0]
 customers.append(dict(customer_id=f'CUST{i+1:04}',customer_name=f'Synthetic Customer {i+1:03}',age=R.randint(18,75),city=city,customer_segment=seg,membership_type=R.choices(['Standard','Plus'],[75,25])[0],registration_date=date(datetime(2024,1,1)+timedelta(days=R.randrange(731)))))
for city,zones in cities.items():
 for zone in zones:
  i=len(stores)+1
  stores.append(dict(store_id=f'ST{i:02}',store_name=f'QuickMart {zone}',city=city,zone=zone,storage_capacity=R.randint(1200,3500),employee_count=R.randint(10,25),delivery_partner_count=R.randint(8,25),operating_since=date(datetime(2023,1,1)+timedelta(days=R.randrange(900)))))
cat_items={'Fruits & Vegetables':['Apple','Banana','Tomato','Potato','Onion','Carrot','Spinach','Orange','Cucumber','Mango','Grapes','Capsicum','Lemon'],'Dairy & Eggs':['Milk','Curd','Paneer','Butter','Cheese','Eggs','Yogurt','Cream','Lassi','Buttermilk','Ghee','Flavoured Milk','Tofu'],'Snacks & Beverages':['Chips','Cola','Juice','Biscuits','Popcorn','Namkeen','Chocolate','Soda','Tea','Coffee','Crackers','Energy Drink','Nuts'],'Grocery & Staples':['Rice','Atta','Dal','Sugar','Salt','Oil','Poha','Suji','Oats','Pasta','Spices','Besan','Millet'],'Frozen Foods':['Frozen Peas','Fries','Nuggets','Momos','Ice Cream','Frozen Corn','Paratha','Frozen Pizza','Veg Patty','Frozen Berries','Frozen Samosa','Frozen Mix'],'Personal Care':['Soap','Shampoo','Toothpaste','Face Wash','Lotion','Deodorant','Hair Oil','Hand Wash','Razor','Sanitizer','Lip Balm','Conditioner'],'Household Essentials':['Detergent','Dishwash','Floor Cleaner','Tissues','Garbage Bags','Sponge','Foil','Paper Towels','Toilet Cleaner','Laundry Liquid','Air Freshener','Scrubber'],'Bakery & Breakfast':['Bread','Bun','Rusk','Cereal','Muesli','Jam','Peanut Butter','Croissant','Muffin','Pav','Bagel','Pancake Mix']}
for cat,names in cat_items.items():
 for name in names:
  price=R.randrange(35,501,5); ratio=R.uniform(.79,.89) if cat in ['Dairy & Eggs','Grocery & Staples'] else R.uniform(.48,.74)
  products.append(dict(product_id=f'PRD{len(products)+1:03}',product_name=name,category=cat,selling_price=price,unit_cost=money(price*ratio),shelf_life_days=R.randint(2,10) if cat=='Fruits & Vegetables' else R.randint(3,30) if cat in ['Dairy & Eggs','Bakery & Breakfast'] else R.randint(90,540),product_status='Active'))
# Exactly 125 placed orders per store; cancellation rates deliberately vary.
cancel_counts=[5,8,18,6,9,16,5,8,15,6,9,15]
assert sum(cancel_counts)==120
for s,ncancel in zip(stores,cancel_counts):
 statuses=['Cancelled']*ncancel+['Delivered']*(125-ncancel); R.shuffle(statuses)
 for status in statuses:
  c=R.choice([x for x in customers if x['city']==s['city']]); oid=f'ORD{len(orders)+1:05}'
  dt=datetime(2026,1,1)+timedelta(days=R.randrange(181),hours=R.randrange(7,23),minutes=R.randrange(60))
  items=[]
  for p in R.sample(products,R.randint(1,5)):
   q=R.randint(1,3); items.append(dict(product_id=p['product_id'],quantity=q,selling_price=p['selling_price'],unit_cost=p['unit_cost'],line_gross=money(q*p['selling_price']),line_product_cost=money(q*p['unit_cost'])))
  gross=money(sum(x['line_gross'] for x in items)); cost=money(sum(x['line_product_cost'] for x in items)); rate=R.choice([0,.05,.10,.15,.20,.25]) if c['customer_segment']=='Budget' else R.choice([0,.05,.10,.15]); discount=money(gross*rate)
  pack=R.randint(5,20) if status=='Delivered' else 0
  orders.append(dict(order_id=oid,customer_id=c['customer_id'],store_id=s['store_id'],order_date=date(dt),order_status=status,payment_method=R.choice(['UPI','Card','Cash on Delivery','Wallet']),gross_order_value=gross,discount_amount=discount,net_order_value=money(gross-discount),total_product_cost=cost,packaging_cost=pack,cancellation_reason=R.choice(['Stock unavailable','Customer cancelled','Delivery capacity','Payment failure']) if status=='Cancelled' else None,items=items))
  if status=='Delivered':
   dist=round(R.uniform(.5,5),1); peak=dt.hour in [8,9,18,19,20,21]; weather=R.choices(['Clear','Rain','Hot'],[65,15,20])[0]; promised=R.choice([15,20,25,30]); stress=int(s['store_id'][2:]) in [3,6,9,12]; actual=max(6,round(7+dist*3+peak*5+(weather=='Rain')*4+stress*8+R.randint(-5,6))); dc=min(80,max(20,round(18+dist*8+peak*8+stress*5+R.randint(-4,7))))
   deliveries.append(dict(delivery_id=f'DEL{len(deliveries)+1:05}',order_id=oid,delivery_distance_km=dist,promised_delivery_minutes=promised,actual_delivery_minutes=actual,delivery_cost=dc,delivery_status='Delivered',peak_hour=peak,weather_condition=weather))
data=dict(customers=customers,products=products,dark_stores=stores,orders=orders,deliveries=deliveries)
# Validate generated source before export. No artificial corruption.
ids={k:{r[{'customers':'customer_id','products':'product_id','dark_stores':'store_id','orders':'order_id','deliveries':'delivery_id'}[k]] for r in v} for k,v in data.items()}
assert [len(v) for v in data.values()]==[300,100,12,1500,1380]
assert all(len(ids[k])==len(v) for k,v in data.items())
assert all(o['customer_id'] in ids['customers'] and o['store_id'] in ids['dark_stores'] and all(i['product_id'] in ids['products'] for i in o['items']) for o in orders)
assert {d['order_id'] for d in deliveries}=={o['order_id'] for o in orders if o['order_status']=='Delivered'} and len({d['order_id'] for d in deliveries})==len(deliveries)
assert all(money(sum(i['line_gross'] for i in o['items']))==o['gross_order_value'] and money(sum(i['line_product_cost'] for i in o['items']))==o['total_product_cost'] and money(o['gross_order_value']-o['discount_amount'])==o['net_order_value'] for o in orders)
assert all(next(c for c in customers if c['customer_id']==o['customer_id'])['city']==next(s for s in stores if s['store_id']==o['store_id'])['city'] for o in orders)
for k,v in data.items(): dump(OUT/f'{k}.json',v)
fulfilled=[o for o in orders if o['order_status']=='Delivered']; revenue=money(sum(o['net_order_value'] for o in fulfilled)); cogs=money(sum(o['total_product_cost'] for o in fulfilled)); packaging=sum(o['packaging_cost'] for o in fulfilled); delivery=sum(d['delivery_cost'] for d in deliveries)
summary=dict(seed=75,counts={k:len(v) for k,v in data.items()},total_documents=sum(map(len,data.values())),order_status=dict(Counter(o['order_status'] for o in orders)),embedded_line_items=sum(len(o['items']) for o in orders),late_deliveries=sum(d['actual_delivery_minutes']>d['promised_delivery_minutes'] for d in deliveries),delivered_net_revenue=revenue,delivered_cogs=cogs,delivery_cost=delivery,packaging_cost=packaging,contribution=money(revenue-cogs-packaging-delivery),validation='All generator assertions passed; MongoDB import not yet performed.')
dump(ROOT/'generation_summary.json',summary); print(json.dumps(summary,indent=2))
