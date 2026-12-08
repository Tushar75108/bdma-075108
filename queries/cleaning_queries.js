{
const d = db.getSiblingDB("aarogya_health_insurance");
const keys = {"customers": "customer_id", "policies": "policy_id", "hospitals": "hospital_id", "claims": "claim_id"};
for (const [k,f] of Object.entries(keys)) { d[k].aggregate([{$sort:{_id:1}},{$group:{_id:"$"+f,ids:{$push:"$_id"},n:{$sum:1}}},{$match:{n:{$gt:1}}}]).forEach(r=>{printjson(d[k].deleteMany({_id:{$in:r.ids.slice(1)}}));}); }
printjson(d.customers.updateOne({customer_id:"CUST003",city:EJSON.parse("null")},{$set:{city:EJSON.parse("\"Delhi\"")}}));
printjson(d.customers.updateOne({customer_id:"CUST008",age:EJSON.parse("-5")},{$set:{age:EJSON.parse("75")}}));
printjson(d.customers.updateOne({customer_id:"CUST014",annual_income:EJSON.parse("\"650000\"")},{$set:{annual_income:EJSON.parse("650000")}}));
printjson(d.policies.updateOne({policy_id:"POL005",payment_frequency:EJSON.parse("\" annual \"")},{$set:{payment_frequency:EJSON.parse("\"Annual\"")}}));
printjson(d.policies.updateOne({policy_id:"POL010",customer_id:EJSON.parse("\"CUST999\"")},{$set:{customer_id:EJSON.parse("\"CUST010\"")}}));
printjson(d.policies.updateOne({policy_id:"POL018",annual_premium:EJSON.parse("-1000")},{$set:{annual_premium:EJSON.parse("9900")}}));
printjson(d.hospitals.updateOne({hospital_id:"HOSP004",network_status:EJSON.parse("\" network \"")},{$set:{network_status:EJSON.parse("\"Network\"")}}));
printjson(d.hospitals.updateOne({hospital_id:"HOSP009",bed_capacity:EJSON.parse("null")},{$set:{bed_capacity:EJSON.parse("90")}}));
printjson(d.claims.updateOne({claim_id:"CLM002",claim_amount:EJSON.parse("\"118000\"")},{$set:{claim_amount:EJSON.parse("118000")}}));
printjson(d.claims.updateOne({claim_id:"CLM006",claim_amount:EJSON.parse("-5000")},{$set:{claim_amount:EJSON.parse("27000")}}));
printjson(d.claims.updateOne({claim_id:"CLM011",claim_status:EJSON.parse("\"pending\"")},{$set:{claim_status:EJSON.parse("\"Pending\"")}}));
printjson(d.claims.updateOne({claim_id:"CLM016",discharge_date:EJSON.parse("{\"$date\": \"2025-02-11T00:00:00Z\"}")},{$set:{discharge_date:EJSON.parse("{\"$date\": \"2025-02-20T00:00:00Z\"}")}}));
printjson(d.claims.updateOne({claim_id:"CLM021",policy_id:EJSON.parse("\"POL999\"")},{$set:{policy_id:EJSON.parse("\"POL022\"")}}));
printjson(d.claims.updateOne({claim_id:"CLM026",hospital_id:EJSON.parse("\"HOSP999\"")},{$set:{hospital_id:EJSON.parse("\"HOSP005\"")}}));
printjson(d.claims.updateOne({claim_id:"CLM032",approved_amount:EJSON.parse("135000")},{$set:{approved_amount:EJSON.parse("116200")}}));

}
