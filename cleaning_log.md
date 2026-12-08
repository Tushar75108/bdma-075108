# Cleaning log

All 18 manifest entries verified against Compass exports. Three exact duplicates removed; 15 field values restored from synthetic source.

| Collection | ID | Issue | Raw | Restored / retained | Result |
|---|---|---|---|---|---|
| customers | CUST003 | missing city | `null` | `"Delhi"` | PASS |
| customers | CUST008 | invalid age | `-5` | `75` | PASS |
| customers | CUST014 | numeric string | `"650000"` | `650000` | PASS |
| policies | POL005 | category formatting | `" annual "` | `"Annual"` | PASS |
| policies | POL010 | broken customer reference | `"CUST999"` | `"CUST010"` | PASS |
| policies | POL018 | negative premium | `-1000` | `9900` | PASS |
| hospitals | HOSP004 | category formatting | `" network "` | `"Network"` | PASS |
| hospitals | HOSP009 | missing capacity | `null` | `90` | PASS |
| claims | CLM002 | numeric string | `"118000"` | `118000` | PASS |
| claims | CLM006 | negative claim amount | `-5000` | `27000` | PASS |
| claims | CLM011 | category case | `"pending"` | `"Pending"` | PASS |
| claims | CLM016 | invalid date sequence | `{"$date": "2025-02-11T00:00:00Z"}` | `{"$date": "2025-02-20T00:00:00Z"}` | PASS |
| claims | CLM021 | broken policy reference | `"POL999"` | `"POL022"` | PASS |
| claims | CLM026 | broken hospital reference | `"HOSP999"` | `"HOSP005"` | PASS |
| claims | CLM032 | approved exceeds claimed | `135000` | `116200` | PASS |
| customers | CUST001 | exact duplicate appended | `2` | `1` | PASS |
| claims | CLM001 | exact duplicate appended | `2` | `1` | PASS |
| claims | CLM003 | exact duplicate appended | `2` | `1` | PASS |

Raw 553 → cleaned 550. Null values that reflect workflow status were retained. Full record comparison: zero unexpected differences, ignoring generated `_id` and equivalent ISO date representations.
