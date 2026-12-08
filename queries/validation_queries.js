{
const d = db.getSiblingDB("aarogya_health_insurance");
const keys = {"customers": "customer_id", "policies": "policy_id", "hospitals": "hospital_id", "claims": "claim_id"};
for (const [k,f] of Object.entries(keys)) { print(k+": "+d[k].countDocuments({})); printjson(d[k].aggregate([{$group:{_id:"$"+f,n:{$sum:1}}},{$match:{n:{$gt:1}}}]).toArray()); }
printjson({record:"CUST003", restored:d.customers.countDocuments({customer_id:"CUST003",city:EJSON.parse("\"Delhi\"")})});
printjson({record:"CUST008", restored:d.customers.countDocuments({customer_id:"CUST008",age:EJSON.parse("75")})});
printjson({record:"CUST014", restored:d.customers.countDocuments({customer_id:"CUST014",annual_income:EJSON.parse("650000")})});
printjson({record:"POL005", restored:d.policies.countDocuments({policy_id:"POL005",payment_frequency:EJSON.parse("\"Annual\"")})});
printjson({record:"POL010", restored:d.policies.countDocuments({policy_id:"POL010",customer_id:EJSON.parse("\"CUST010\"")})});
printjson({record:"POL018", restored:d.policies.countDocuments({policy_id:"POL018",annual_premium:EJSON.parse("9900")})});
printjson({record:"HOSP004", restored:d.hospitals.countDocuments({hospital_id:"HOSP004",network_status:EJSON.parse("\"Network\"")})});
printjson({record:"HOSP009", restored:d.hospitals.countDocuments({hospital_id:"HOSP009",bed_capacity:EJSON.parse("90")})});
printjson({record:"CLM002", restored:d.claims.countDocuments({claim_id:"CLM002",claim_amount:EJSON.parse("118000")})});
printjson({record:"CLM006", restored:d.claims.countDocuments({claim_id:"CLM006",claim_amount:EJSON.parse("27000")})});
printjson({record:"CLM011", restored:d.claims.countDocuments({claim_id:"CLM011",claim_status:EJSON.parse("\"Pending\"")})});
printjson({record:"CLM016", restored:d.claims.countDocuments({claim_id:"CLM016",discharge_date:EJSON.parse("{\"$date\": \"2025-02-20T00:00:00Z\"}")})});
printjson({record:"CLM021", restored:d.claims.countDocuments({claim_id:"CLM021",policy_id:EJSON.parse("\"POL022\"")})});
printjson({record:"CLM026", restored:d.claims.countDocuments({claim_id:"CLM026",hospital_id:EJSON.parse("\"HOSP005\"")})});
printjson({record:"CLM032", restored:d.claims.countDocuments({claim_id:"CLM032",approved_amount:EJSON.parse("116200")})});
for (const [a,b,f] of [["policies","customers","customer_id"],["claims","policies","policy_id"],["claims","hospitals","hospital_id"]]) printjson({reference:a+"->"+b,broken:d[a].aggregate([{$lookup:{from:b,localField:f,foreignField:f,as:"m"}},{$match:{m:{$size:0}}}]).toArray().length});
printjson({badDates:d.claims.countDocuments({$expr:{$lt:["$discharge_date","$admission_date"]}}),badAmounts:d.claims.countDocuments({$expr:{$gt:["$approved_amount","$claim_amount"]}})});
for(const [k,f] of Object.entries(keys)) print(d[k].createIndex({[f]:1},{unique:true}));
}
