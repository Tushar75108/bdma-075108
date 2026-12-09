import json, pathlib, collections as C, statistics as S
root=pathlib.Path(__file__).resolve().parent; out=root/'query_results'; out.mkdir(exist_ok=True); clean=root/'cleaned_data'
D={}; ids={'customers':'customer_id','products':'product_id','dark_stores':'store_id','orders':'order_id','deliveries':'delivery_id'}
for n,k in ids.items():
 D[n]=json.loads((clean/f'{n}.json').read_text()); raw=json.loads((root/'raw_data'/f'{n}.json').read_text())
 def norm(x):
  if isinstance(x,dict): return {k:norm(v) for k,v in x.items() if k!='_id'} if '$date' not in x else x['$date'].replace('.000Z','Z')
  if isinstance(x,list): return [norm(v) for v in x]
  return x
 assert len(raw)==len(D[n]) and {x[k]:norm(x) for x in raw}=={x[k]:norm(x) for x in D[n]}; assert len({x[k] for x in D[n]})==len(D[n])
c,s,pr,d=[{x[k]:x for x in D[n]} for n,k in [('customers','customer_id'),('dark_stores','store_id'),('products','product_id'),('deliveries','order_id')]]
o=D['orders']; delivered=[x for x in o if x['order_status']=='Delivered']; cancelled=[x for x in o if x['order_status']=='Cancelled']; late=lambda x:x['actual_delivery_minutes']>x['promised_delivery_minutes']; pct=lambda a,b:round(100*a/b,2); avg=lambda a:round(S.mean(a),2); money=lambda a:round(a,2)
assert len(d)==len(D['deliveries']) and set(d)=={x['order_id'] for x in delivered}
assert len(o)==len(delivered)+len(cancelled)
for x in o:
 assert c[x['customer_id']]['city']==s[x['store_id']]['city']; assert bool(x['cancellation_reason'])==(x['order_status']=='Cancelled'); assert x['gross_order_value']>0 and 0<=x['discount_amount']<=x['gross_order_value']; assert abs(x['gross_order_value']-sum(i['line_gross'] for i in x['items']))<.005; assert abs(x['net_order_value']-x['gross_order_value']+x['discount_amount'])<.005; assert abs(x['total_product_cost']-sum(i['line_product_cost'] for i in x['items']))<.005
 for i in x['items']:
  assert i['product_id'] in pr and 1<=i['quantity']<=3 and abs(i['line_gross']-i['quantity']*i['selling_price'])<.005 and abs(i['line_product_cost']-i['quantity']*i['unit_cost'])<.005
R={}; R['Q13A']={'total_orders':len(o),'delivered_orders':len(delivered),'cancelled_orders':len(cancelled),'fulfilment_rate':pct(len(delivered),len(o)),'cancellation_rate':pct(len(cancelled),len(o))}
def delivery_stats(a):
 return dict(total_deliveries=len(a),late_deliveries=sum(map(late,a)),late_delivery_rate=pct(sum(map(late,a)),len(a)),average_delivery_time=avg([x['actual_delivery_minutes'] for x in a]),average_delivery_cost=avg([x['delivery_cost'] for x in a]))
R['Q13B']=delivery_stats(list(d.values())); R['Q13B']['on_time_deliveries']=len(d)-R['Q13B']['late_deliveries']; R['Q13B']['average_promised_time']=avg([x['promised_delivery_minutes'] for x in d.values()])
def groups(a,key):
 g=C.defaultdict(list)
 for x in a:g[key(x)].append(x)
 return g
R['Q14']=[]
for k,a in groups(o,lambda x:x['store_id']).items():
 ds=[d[x['order_id']] for x in a if x['order_id'] in d]; st=delivery_stats(ds); R['Q14'].append(dict(store_id=k,store_name=s[k]['store_name'],city=s[k]['city'],zone=s[k]['zone'],total_orders=len(a),delivered_orders=len(ds),cancelled_orders=len(a)-len(ds),cancellation_rate=pct(len(a)-len(ds),len(a)),**st))
R['Q14'].sort(key=lambda x:-x['late_delivery_rate'])
for q,key in [('Q15',lambda x:'Peak Hours' if x['peak_hour'] else 'Non-Peak Hours'),('Q16A',lambda x:'Short' if x['delivery_distance_km']<=2 else 'Medium' if x['delivery_distance_km']<=3.5 else 'Long'),('Q16B',lambda x:x['weather_condition'])]:R[q]=[dict(group=k,**delivery_stats(a)) for k,a in groups(list(d.values()),key).items()]
for q,key in [('Q17',lambda x:x['cancellation_reason']),('Q17B',lambda x:s[x['store_id']]['store_name']+' | '+x['cancellation_reason'])]:R[q]=sorted([dict(group=k,cancelled_orders=len(a),cancelled_order_value=money(sum(x['net_order_value'] for x in a))) for k,a in groups(cancelled,key).items()],key=lambda x:-x['cancelled_orders'])
R['Q17B']=R['Q17B'][:10]
for x in delivered:x['contribution']=money(x['net_order_value']-x['total_product_cost']-x['packaging_cost']-d[x['order_id']]['delivery_cost'])
def fin(a):
 n=sum(x['net_order_value'] for x in a); c=sum(x['contribution'] for x in a); g=sum(x['gross_order_value'] for x in a); dis=sum(x['discount_amount'] for x in a);return dict(total_orders=len(a),gross_sales=money(g),total_discount=money(dis),net_revenue=money(n),contribution=money(c),contribution_margin=pct(c,n),discount_rate=pct(dis,g))
R['Q18']=fin(delivered);R['Q18'].update(product_cost=money(sum(x['total_product_cost'] for x in delivered)),delivery_cost=sum(x['delivery_cost'] for x in d.values()),packaging_cost=sum(x['packaging_cost'] for x in delivered),average_order_value=money(R['Q18']['net_revenue']/len(delivered)))
R['Q19']=sorted([dict(customer_segment=k,**fin(a)) for k,a in groups(delivered,lambda x:c[x['customer_id']]['customer_segment']).items()],key=lambda x:-x['net_revenue'])
cat=C.defaultdict(lambda:[0,0,0.,0.])
for x in delivered:
 for i in x['items']:
  w=i['line_gross']/x['gross_order_value']; z=cat[pr[i['product_id']]['category']]; z[0]+=1;z[1]+=i['quantity'];z[2]+=i['line_gross']-w*x['discount_amount'];z[3]+=i['line_gross']-i['line_product_cost']-w*(x['discount_amount']+x['packaging_cost']+d[x['order_id']]['delivery_cost'])
R['Q20']=sorted([dict(category=k,total_line_items=a[0],units_sold=a[1],net_revenue=money(a[2]),contribution=money(a[3]),contribution_margin=pct(a[3],a[2])) for k,a in cat.items()],key=lambda x:-x['net_revenue'])
def band(x):
 t=x['discount_amount']/x['gross_order_value']*100;return 'A: No Discount' if t==0 else 'B: Up to 10%' if t<=10 else 'C: Above 10% to 20%' if t<=20 else 'D: Above 20%'
R['Q21']=sorted([dict(discount_band=k,**fin(a)) for k,a in groups(delivered,band).items()],key=lambda x:x['discount_band']); neg=[x for x in delivered if x['contribution']<0]; R['Q22A']=dict(loss_making_orders=len(neg),total_negative_contribution=money(sum(x['contribution'] for x in neg)),average_negative_contribution=avg([x['contribution'] for x in neg]));R['Q22B']=[{k:x[k] for k in ['order_id','gross_order_value','discount_amount','net_order_value','total_product_cost','packaging_cost','contribution']}|{'delivery_cost':d[x['order_id']]['delivery_cost']} for x in sorted(neg,key=lambda x:x['contribution'])[:10]]
R['Q23']=dict(order_revenue=R['Q18']['net_revenue'],line_revenue=money(sum(a[2] for a in cat.values())),order_contribution=R['Q18']['contribution'],line_contribution=money(sum(a[3] for a in cat.values())));R['Q23'].update(revenue_difference=money(R['Q23']['order_revenue']-R['Q23']['line_revenue']),contribution_difference=money(R['Q23']['order_contribution']-R['Q23']['line_contribution']))
(out/'independent_results.json').write_text(json.dumps(R,indent=2)); print(json.dumps({k:R[k] for k in ['Q14','Q15','Q16A','Q17','Q18','Q19','Q20','Q21','Q22A','Q23']},indent=1))
