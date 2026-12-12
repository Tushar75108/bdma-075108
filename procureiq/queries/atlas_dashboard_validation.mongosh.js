// Read-only checks. Run in mongosh connected to the intended Atlas cluster.
const d = db.getSiblingDB("procureiq_lite");
for (const c of ["contract_awards","suppliers","projects","dashboard_analytics"]) printjson({collection:c,count:d.getCollection(c).countDocuments({})});
printjson(d.dashboard_analytics.aggregate([{$group:{_id:"$dataset",count:{$sum:1},award:{$sum:"$award_usd"},contracts:{$sum:"$contracts"}}},{$sort:{_id:1}}]).toArray());
printjson(d.dashboard_analytics.find({dataset:"kpi"}).sort({label:1}).toArray());
printjson(d.dashboard_analytics.find({dataset:"strategy",sort_order:{$lte:10}}).sort({sort_order:1}).toArray());
printjson(d.dashboard_analytics.find({dataset:"sensitivity"}).sort({top3_frequency:-1,label:1}).toArray());
// Expected 357 derived rows, 14 datasets, 24,691 source rows; annual/market/region/competition each $38,160,001,785.44; target methods 4,178 and $17,306,195,509.29. Compare within cents for chart doubles.
