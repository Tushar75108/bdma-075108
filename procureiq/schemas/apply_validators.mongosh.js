// Optional fresh deployment only. Never run against populated collections.
const target = db.getSiblingDB("procureiq_lite");
const validators = {
  "contract_awards": {
    "$jsonSchema": {
      "bsonType": "object",
      "required": [
        "_id",
        "project_id",
        "region",
        "borrower_country",
        "borrower_country_code",
        "procurement_category",
        "procurement_method",
        "project_global_practice",
        "contract_signing_date",
        "fiscal_year",
        "in_analysis_scope",
        "supplier_allocations",
        "supplier_count",
        "contract_value_usd"
      ],
      "additionalProperties": false,
      "properties": {
        "_id": {
          "bsonType": "string",
          "minLength": 1
        },
        "project_id": {
          "bsonType": "string",
          "minLength": 1
        },
        "region": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "borrower_country": {
          "bsonType": "string",
          "minLength": 1
        },
        "borrower_country_code": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "procurement_category": {
          "bsonType": "string",
          "minLength": 1,
          "enum": [
            "Works"
          ]
        },
        "procurement_method": {
          "bsonType": "string",
          "minLength": 1
        },
        "project_global_practice": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "contract_signing_date": {
          "bsonType": "date"
        },
        "fiscal_year": {
          "bsonType": "int",
          "minimum": 2024,
          "maximum": 2026
        },
        "in_analysis_scope": {
          "bsonType": "bool"
        },
        "supplier_allocations": {
          "bsonType": "array",
          "items": {
            "bsonType": "object",
            "required": [
              "supplier_id",
              "supplier_country",
              "supplier_country_code",
              "supplier_contract_amount_usd",
              "is_zero_value",
              "unknown_supplier_id"
            ],
            "additionalProperties": false,
            "properties": {
              "supplier_id": {
                "bsonType": "string",
                "minLength": 1
              },
              "supplier_country": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "supplier_country_code": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "supplier_contract_amount_usd": {
                "bsonType": "decimal",
                "minimum": 0
              },
              "is_zero_value": {
                "bsonType": "bool"
              },
              "unknown_supplier_id": {
                "bsonType": "bool"
              }
            }
          },
          "minItems": 1
        },
        "supplier_count": {
          "bsonType": "int",
          "minimum": 1
        },
        "contract_value_usd": {
          "bsonType": "decimal",
          "minimum": 100000
        }
      }
    }
  },
  "suppliers": {
    "$jsonSchema": {
      "bsonType": "object",
      "required": [
        "_id",
        "observations",
        "name_conflict",
        "country_code_conflict",
        "unknown_supplier_id"
      ],
      "additionalProperties": false,
      "properties": {
        "_id": {
          "bsonType": "string",
          "minLength": 1
        },
        "observations": {
          "bsonType": "array",
          "items": {
            "bsonType": "object",
            "required": [
              "name",
              "country",
              "country_code"
            ],
            "additionalProperties": false,
            "properties": {
              "name": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "country": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "country_code": {
                "bsonType": [
                  "string",
                  "null"
                ]
              }
            }
          },
          "minItems": 1
        },
        "name_conflict": {
          "bsonType": "bool"
        },
        "country_code_conflict": {
          "bsonType": "bool"
        },
        "unknown_supplier_id": {
          "bsonType": "bool"
        }
      }
    }
  },
  "projects": {
    "$jsonSchema": {
      "bsonType": "object",
      "required": [
        "_id",
        "project_name",
        "country",
        "region",
        "project_status",
        "sectors"
      ],
      "additionalProperties": false,
      "properties": {
        "_id": {
          "bsonType": "string",
          "minLength": 1
        },
        "project_name": {
          "bsonType": "string",
          "minLength": 1
        },
        "country": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "region": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "project_status": {
          "bsonType": [
            "string",
            "null"
          ]
        },
        "sectors": {
          "bsonType": "array",
          "items": {
            "bsonType": "object",
            "required": [
              "major_sector",
              "sector",
              "sector_percent"
            ],
            "additionalProperties": false,
            "properties": {
              "major_sector": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "sector": {
                "bsonType": [
                  "string",
                  "null"
                ]
              },
              "sector_percent": {
                "bsonType": "decimal",
                "minimum": 0,
                "maximum": 100
              }
            }
          },
          "minItems": 0
        }
      }
    }
  }
};
for (const name of Object.keys(validators)) { if (!target.getCollectionNames().includes(name) || target.getCollection(name).countDocuments({}) !== 0) throw new Error("Expected existing empty collection: "+name); }
for (const [name, validator] of Object.entries(validators)) { const result=target.runCommand({collMod:name,validator,validationLevel:"strict",validationAction:"error"}); if (!result.ok) throw new Error(JSON.stringify(result)); printjson(result); }
