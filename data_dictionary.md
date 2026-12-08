# Data dictionary

All data are synthetic; monetary fields are INR. Dates are BSON dates represented by Extended JSON.

## customers (100 documents)

| Field | BSON type | Definition | Example |
|---|---|---|---|
| `_id` | ObjectId | MongoDB-generated document identifier | `{"$oid": "6b183074bdf6a258a8491c81"}` |
| `customer_id` | String | Customer business identifier; reference in policies | `"CUST001"` |
| `customer_name` | String | Synthetic customer name | `"Kabir Patel"` |
| `age` | Integer | Age in years | `68` |
| `gender` | String | Synthetic gender category | `"Male"` |
| `city` | String | City of residence or hospital location | `"Mumbai"` |
| `state` | String | State of residence or hospital location | `"Maharashtra"` |
| `occupation` | String | Occupation category | `"Self-employed"` |
| `annual_income` | Integer | Annual income in INR | `650000` |
| `registration_date` | Date | Customer registration date | `{"$date": "2022-04-15T00:00:00.000Z"}` |

## policies (120 documents)

| Field | BSON type | Definition | Example |
|---|---|---|---|
| `_id` | ObjectId | MongoDB-generated document identifier | `{"$oid": "6b1830a3bdf6a258a8491ce7"}` |
| `policy_id` | String | Policy business identifier; reference in claims | `"POL001"` |
| `customer_id` | String | Customer business identifier; reference in policies | `"CUST001"` |
| `policy_type` | String | Insurance product category | `"Individual"` |
| `sum_insured` | Integer | Coverage limit in INR | `300000` |
| `annual_premium` | Integer | Annual premium in INR | `8300` |
| `start_date` | Date | Coverage start date | `{"$date": "2024-08-29T00:00:00.000Z"}` |
| `expiry_date` | Date | Coverage end date | `{"$date": "2025-08-28T00:00:00.000Z"}` |
| `policy_status` | String | Status at 2025-12-31 | `"Expired"` |
| `payment_frequency` | String | Premium payment interval | `"Quarterly"` |

## hospitals (30 documents)

| Field | BSON type | Definition | Example |
|---|---|---|---|
| `_id` | ObjectId | MongoDB-generated document identifier | `{"$oid": "6b1830bdbdf6a258a8491d60"}` |
| `hospital_id` | String | Hospital business identifier; reference in claims | `"HOSP001"` |
| `hospital_name` | String | Synthetic hospital name | `"Delhi Lotus Hospital 01"` |
| `city` | String | City of residence or hospital location | `"Delhi"` |
| `state` | String | State of residence or hospital location | `"Delhi"` |
| `hospital_type` | String | Ownership category | `"Government"` |
| `network_status` | String | Insurer network participation | `"Network"` |
| `bed_capacity` | Integer | Number of beds | `230` |

## claims (300 documents)

| Field | BSON type | Definition | Example |
|---|---|---|---|
| `_id` | ObjectId | MongoDB-generated document identifier | `{"$oid": "6b1830dbbdf6a258a8491d82"}` |
| `claim_id` | String | Claim business identifier | `"CLM001"` |
| `policy_id` | String | Policy business identifier; reference in claims | `"POL115"` |
| `hospital_id` | String | Hospital business identifier; reference in claims | `"HOSP013"` |
| `claim_type` | String | Cashless or reimbursement | `"Reimbursement"` |
| `admission_date` | Date | Admission date | `{"$date": "2025-07-11T00:00:00.000Z"}` |
| `discharge_date` | Date | Discharge date | `{"$date": "2025-07-14T00:00:00.000Z"}` |
| `claim_date` | Date | Claim filing date | `{"$date": "2025-07-17T00:00:00.000Z"}` |
| `claim_amount` | Integer | Submitted amount in INR | `137000` |
| `approved_amount` | Integer / Null | Approved amount in INR; null for pending | `85400` |
| `claim_status` | String | Workflow state | `"Pending"` |
| `settlement_date` | Date / Null | Settlement date; null if not settled | `{"$date": "2025-10-23T00:00:00.000Z"}` |
| `rejection_reason` | Null / String | Reason for rejection; null otherwise | `"Policy exclusion"` |
| `treatment_details` | Object | Embedded treatment document | `{"diagnosis": "Fracture", "treatment_type": "Surgical", "hospitalization_days": 3}` |

### Embedded treatment_details

| Field | Type | Definition |
|---|---|---|
| `diagnosis` | String | Synthetic diagnosis category |
| `treatment_type` | String | Medical or surgical |
| `hospitalization_days` | Integer | Discharge minus admission in days |
