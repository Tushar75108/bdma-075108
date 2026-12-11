# Reproducibility notes

The checked-in Lite EJSON exports are ready for offline demo or fresh MongoDB import. Existing Atlas data does not need reimporting. To reconstruct from the original raw World Bank downloads, retain the dated source files listed in `data/lite_validation_report.json`. Install dashboard dependencies plus openpyxl and numpy for ETL. Use a fresh output directory for each stage; do not disable Python assertions.

1. `python etl/01_data_profiling.py --raw-dir RAW --out-dir PROFILE`
2. `python etl/phase2/02_clean_transform.py --raw-dir RAW --out-dir PHASE2`
3. `python etl/schema_helpers.py --staging-dir PHASE2/mongodb_ready --out-dir PHASE3`
4. Archive `PHASE3/deployment_ready/` as `RAW/ProcureIQ_Phase3_Deployment_Ready.zip` with `deployment_ready/` as the internal top-level folder.
5. `python etl/prepare_lite.py --source-dir RAW --out-dir LITE`

The Lite preparation script fixes the shared-string-schema aliasing error from the initial prototype. The included corrected `schemas/schema_validators.json` and guarded `schemas/apply_validators.mongosh.js` are authoritative for the final Lite database; older full-stage validators and scripts target the historical full-scope architecture. Do not run fresh-deployment commands against existing populated collections. `prepare_lite.py` depends on the original raw inputs and compact intermediate archive; the latter is not duplicated here. Raw source and intermediate full-stage archive are not part of the publication bundle.

This reconstruction sequence has not been rerun end-to-end during Hour 13. All existing final Lite exports have been validated against the corrected schema, and all 19 dashboard analytics tests passed again.
