"""Fresh reproduction only. Default is local BSON preflight, no network."""
import argparse
import os
from pathlib import Path
from bson import BSON, json_util
from pymongo import MongoClient

EXPECTED = {"projects": 906, "suppliers": 10625, "contract_awards": 13160, "dashboard_analytics": 357}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    schemas = json_util.loads((root/"schemas/schema_validators.json").read_text(encoding="utf-8"))
    data = {}
    for name, count in EXPECTED.items():
        rows = json_util.loads((root/"data"/(name+".json")).read_text(encoding="utf-8"))
        if len(rows) != count or len({r["_id"] for r in rows}) != count:
            raise ValueError("Unexpected count or duplicate ID: "+name)
        for row in rows:
            BSON.encode(row)
        if name != "dashboard_analytics" and "$jsonSchema" not in schemas[name]:
            raise ValueError("Missing validator: "+name)
        data[name] = rows
    print("Local BSON preflight passed:", EXPECTED)
    if not args.apply:
        return
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        raise ValueError("Set MONGODB_URI privately")
    with MongoClient(uri, serverSelectionTimeoutMS=10000) as client:
        db = client["procureiq_reproduction"]
        if db.list_collection_names():
            raise ValueError("Reproduction database must be empty")
        for name, rows in data.items():
            options = {"validator": schemas[name], "validationLevel": "strict", "validationAction": "error"} if name in schemas else {}
            db.create_collection(name, **options)
            for i in range(0, len(rows), 500):
                db[name].insert_many(rows[i:i+500], ordered=True)
            if db[name].count_documents({}) != EXPECTED[name]:
                raise RuntimeError("Count mismatch: "+name)
        db.contract_awards.create_index([("borrower_country_code",1),("fiscal_year",1),("contract_value_usd",-1)], name="idx_market_year_value_esr")
        print("Loaded procureiq_reproduction. Validate before use.")
if __name__ == "__main__":
    main()
