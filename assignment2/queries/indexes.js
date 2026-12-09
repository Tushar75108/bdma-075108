{
const qm=db.getSiblingDB('quickmart_analytics');
for(const [n,k] of Object.entries({customers:'customer_id',products:'product_id',dark_stores:'store_id',orders:'order_id',deliveries:'delivery_id'})) print(qm[n].createIndex({[k]:1},{unique:true}));
print(qm.deliveries.createIndex({order_id:1},{unique:true}));
}
