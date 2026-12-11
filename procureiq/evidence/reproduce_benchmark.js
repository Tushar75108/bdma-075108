// Run in mongosh connected to the intended Atlas cluster.
// Read-only by default; no need to run for the completed milestone.
const c = db.getSiblingDB("procureiq_lite").getCollection("contract_awards");
const filter = {borrower_country_code:"ET", fiscal_year:2026, contract_value_usd:{$gte:1000000,$lte:20000000}};
const query = () => c.find(filter).sort({contract_value_usd:-1}).limit(20);
// Historical baseline was measured before the compound index existed.
// For a repeatable scan comparison now, use a natural hint (not identical to the original unhinted baseline).
for (let i=0;i<5;i++) print(EJSON.stringify(query().hint({$natural:1}).explain("executionStats")));
// Approved index creation command, already executed on Atlas:
// c.createIndex({borrower_country_code:1,fiscal_year:1,contract_value_usd:-1},{name:"idx_market_year_value_esr"});
// Repeat the unhinted optimized query and inspect the winning plan.
for (let i=0;i<5;i++) print(EJSON.stringify(query().explain("executionStats")));
printjson(c.getIndexes());
