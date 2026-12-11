# ProcureIQ | Post-cleaning quality report

**Milestone:** Day 1, Hour 2 — local transformation only.  
**Source snapshot:** awards dated 10 December 2026; original `all.xlsx` reference workbook.  
**Decision:** Passed the executed local validation checks; proceed to architecture review, not production import.

## Executed validation results

72 checks passed, including source SHA-256 equality, identifier uniqueness, dates, fiscal year consistency, project relationship integrity, Indian shared-field reconciliation, serialized document counts and exact allocated USD totals. The JSON files were read back independently; no dangling project/supplier references or duplicate allocation IDs within contracts were found.

| Metric | Result |
|---|---:|
| Global source and retained allocations | 301,238 |
| Indian reconciliation allocations | 36,051 |
| Contract documents | 288,703 |
| Supplier documents | 192,829 |
| Referenced project documents | 3,188 |
| FY2020–FY2026 allocations | 293,344 |
| FY2020–FY2026 Indian allocations | 35,889 |
| Maximum allocations in one contract | 42 |
| Contract groups with varying contract-level fields | 0 |
| Missing or invalid award dates/amounts | 0 |
| Negative award amounts | 0 |
| Zero award amounts retained and flagged | 9 |

## Financial reconciliation (USD)

| Scope | Source | Serialized | Difference |
|---|---:|---:|---:|
| Global all fiscal years | 140,560,379,072.53 | 140,560,379,072.53 | 0.00 |
| India all fiscal years | 11,474,043,825.78 | 11,474,043,825.78 | 0.00 |
| Global FY2020–FY2026 | 133,084,063,963.62 | 133,084,063,963.62 | 0.00 |
| India FY2020–FY2026 | 11,143,094,164.81 | 11,143,094,164.81 | 0.00 |

The separate Indian awards CSV is a reconciliation source only. No amounts have been imputed, rounded to a different precision, or appended twice.

## Transformation decisions and exceptions

| Issue | Treatment |
|---|---|
| 32,613 missing global practice labels | Retained as null in JSON; sector metadata not substituted |
| 10,337 missing borrower country codes | Retained as null; no geographic inference |
| 29 missing supplier country codes | Retained as null; no historical nationality inference |
| 582 supplier IDs with varying names | All observed names and corresponding country observations retained; conflict flagged |
| 194 supplier IDs with varying country codes | All observed codes retained; use award-level registration for geographic measures |
| Nine zero-value allocations | Retained with explicit flag |
| 7,894 incomplete FY2027 global rows | Retained, marked outside full-year analysis scope |
| Supporting worksheet duplicates | Remove exact duplicates after edge-whitespace normalization; preserve source workbook |

### Supporting worksheets

| Worksheet | Raw | Cleaned | Removed |
|---|---:|---:|---:|
| World Bank Projects | 28,289 | 28,289 | 0 |
| Themes | 222,697 | 219,967 | 2,730 |
| Sectors | 57,995 | 57,995 | 0 |
| GEO Locations | 84,495 | 84,360 | 135 |
| Financers | 32,369 | 32,366 | 3 |
| Total | 425,845 | 422,977 | 2,868 |

Two additional financer duplicates became identical only after trimming whitespace, compared with the 2,866 exact raw duplicate rows in Phase 1. All cleaned workbook rows remain available in CSV. The project staging subset contains 46,818 theme rows, 9,389 sector rows, 32,098 location rows and 5,875 financer rows nested under the 3,188 referenced projects. These are one-to-many arrays, not flattened joins; never sum procurement amounts after unwinding independent metadata arrays without preserving the appropriate grain.

## Readiness and outstanding decisions

- Contract fields were identical across all grouped allocations after normalization, supporting one document per contract. Supplier registration is stored on the historical allocation, not inferred from a supplier master.
- The supplier identity exceptions report lists affected supplier IDs and observed name/country pairs. These inconsistencies were flagged, not claimed to be corrected.
- Project and child metadata text is preserved pending explicit typing, unit validation and strict schema decisions in Hour 3. The award documents already contain Extended JSON dates and decimals.
- Largest JSON lines: contracts 9,755 bytes; suppliers 605 bytes; projects 67,899 bytes. These are serialized JSON sizes, not actual BSON or storage sizes. PyMongo was not installed in the execution environment; validate actual BSON encoding and Atlas capacity before import. The full staging set is sizable; consider a justified analytical subset only if capacity requires it, with fresh reconciliation.
- All three original source hashes were unchanged. No MongoDB or GitHub operations were performed.

For the individual checks, exact financial amounts, source hashes and decisions, see the accompanying CSV and JSON reports.
