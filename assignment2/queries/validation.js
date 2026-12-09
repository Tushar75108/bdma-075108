{
const qdb=db.getSiblingDB('quickmart_analytics');
const keys={customers:'customer_id',products:'product_id',dark_stores:'store_id',orders:'order_id',deliveries:'delivery_id'};
const expected={customers:300,products:100,dark_stores:12,orders:1500,deliveries:1380};
const report=(label,value)=>printjson({check:label,result:value});
for(const [n,k] of Object.entries(keys)){
 const col=qdb[n]; report(n+' count',col.countDocuments({})); report(n+' count mismatch',col.countDocuments({})!==expected[n]); report(n+' duplicate groups',col.aggregate([{$group:{_id:'$'+k,n:{$sum:1}}},{$match:{n:{$gt:1}}}]).toArray().length);report(n+' missing ID',col.countDocuments({[k]:null}));
}
const fields={customers:'customer_name age city customer_segment membership_type registration_date',products:'product_name category selling_price unit_cost shelf_life_days product_status',dark_stores:'store_name city zone storage_capacity employee_count delivery_partner_count operating_since',orders:'customer_id store_id order_date order_status payment_method gross_order_value discount_amount net_order_value total_product_cost packaging_cost items',deliveries:'order_id delivery_distance_km promised_delivery_minutes actual_delivery_minutes delivery_cost delivery_status peak_hour weather_condition'};
for(const [n,f] of Object.entries(fields)) report(n+' missing required fields',qdb[n].countDocuments({$or:f.split(' ').map(k=>({[k]:null}))}));
for(const [n,k,t] of [['orders','order_date','date'],['customers','registration_date','date'],['dark_stores','operating_since','date'],['orders','net_order_value','number'],['orders','total_product_cost','number'],['deliveries','delivery_cost','number']]) report(n+'.'+k+' invalid type',qdb[n].countDocuments({[k]:{$not:{$type:t}}}));
for(const [n,filter] of [['customers',{$or:[{age:{$lt:18}},{age:{$gt:75}}]}],['products',{$or:[{selling_price:{$lte:0}},{unit_cost:{$lt:0}},{$expr:{$gt:['$unit_cost','$selling_price']}}]}],['deliveries',{$or:[{delivery_distance_km:{$lt:.5}},{delivery_distance_km:{$gt:5}},{actual_delivery_minutes:{$lte:0}},{promised_delivery_minutes:{$nin:[15,20,25,30]}},{delivery_cost:{$lt:20}},{delivery_cost:{$gt:80}}]}],['orders',{$or:[{order_status:{$nin:['Delivered','Cancelled']}},{order_date:{$lt:ISODate('2026-01-01')}},{order_date:{$gte:ISODate('2026-07-01')}}]}]]) report(n+' range violations',qdb[n].countDocuments(filter));
for(const [n,t,l,f] of [['orders','customers','customer_id','customer_id'],['orders','dark_stores','store_id','store_id'],['deliveries','orders','order_id','order_id'],['orders','products','items.product_id','product_id']]) report(n+' -> '+t,qdb[n].aggregate([...(t==='products'?[{$unwind:'$items'}]:[]),{$lookup:{from:t,localField:l,foreignField:f,as:'matches'}},{$match:{matches:{$size:0}}}]).toArray().length);
const join={$lookup:{from:'deliveries',localField:'order_id',foreignField:'order_id',as:'delivery'}};
report('order delivery mismatch',qdb.orders.aggregate([join,{$match:{$expr:{$ne:[{$size:'$delivery'},{$cond:[{$eq:['$order_status','Delivered']},1,0]}]}}}]).toArray().length);
report('cancellation reason mismatch',qdb.orders.countDocuments({$or:[{order_status:'Cancelled',cancellation_reason:null},{order_status:'Delivered',cancellation_reason:{$ne:null}}]}));
const mismatch=(a,b)=>({$gt:[{$abs:{$subtract:[a,b]}},.005]});
report('order arithmetic mismatch',qdb.orders.aggregate([{$match:{$expr:{$or:[mismatch('$gross_order_value',{$sum:'$items.line_gross'}),mismatch('$net_order_value',{$subtract:['$gross_order_value','$discount_amount']}),mismatch('$total_product_cost',{$sum:'$items.line_product_cost'})]}}}]).toArray().length);
report('line arithmetic mismatch',qdb.orders.aggregate([{$unwind:'$items'},{$match:{$expr:{$or:[{$lt:['$items.quantity',1]},{$gt:['$items.quantity',3]},mismatch('$items.line_gross',{$multiply:['$items.quantity','$items.selling_price']}),mismatch('$items.line_product_cost',{$multiply:['$items.quantity','$items.unit_cost']})]}}}]).toArray().length);
report('line count',qdb.orders.aggregate([{$unwind:'$items'},{$count:'n'}]).toArray());report('status',qdb.orders.aggregate([{$group:{_id:'$order_status',n:{$sum:1}}}]).toArray());
// Run indexes.js only after validation passes.
}
