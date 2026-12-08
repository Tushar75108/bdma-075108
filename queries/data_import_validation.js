{
const d = db.getSiblingDB("aarogya_health_insurance");
for (const k of ["customers", "policies", "hospitals", "claims"]) { print(k); print(d[k].countDocuments({})); printjson(d[k].findOne()); }
}
