# Data preparation and reproduction

The four final Extended JSON exports in [data/](../data/) support local analysis and fresh MongoDB reproduction. Raw World Bank downloads and the intermediate deployment archive are maintained separately; original input hashes are recorded in [lite_validation_report.json](../data/lite_validation_report.json).

## Reproduce from final exports

Run from the procureiq directory:

```bash
python -m pip install -r requirements.txt
python etl/load_atlas.py
python -m pytest tests
```

The loader performs offline BSON encoding, count and duplicate-ID preflight. Optional `python etl/load_atlas.py --apply` reads MONGODB_URI from the private environment, creates collections in an empty database named procureiq_reproduction, applies source validators and builds the ESR index. It refuses a nonempty database. The write path has not been independently tested; a partial failure is not automatically rolled back. Do not run against or replace the live database.

## Reconstruct from source files

With the original dated inputs, install openpyxl and numpy in addition to the project dependencies. Use new output directories for every stage:

1. `python etl/01_data_profiling.py --raw-dir RAW --out-dir PROFILE`
2. `python etl/phase2/02_clean_transform.py --raw-dir RAW --out-dir PHASE2`
3. `python etl/schema_helpers.py --staging-dir PHASE2/mongodb_ready --out-dir PHASE3`
4. Archive PHASE3/deployment_ready/ into RAW/ProcureIQ_Phase3_Deployment_Ready.zip with deployment_ready/ as the internal top-level folder.
5. `python etl/prepare_lite.py --source-dir RAW --out-dir LITE`

RAW, PROFILE, PHASE2, PHASE3 and LITE are directory placeholders. Do not disable assertions. This full reconstruction sequence has not been rerun end-to-end; the final checked-in exports are the reproduction baseline. The [final validators](../schemas/schema_validators.json) supersede intermediate full-scope validators.

See [data sources](../documentation/DATA_SOURCES.md) and [model](../documentation/MODEL.md).
