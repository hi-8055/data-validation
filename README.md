# API Data Validation Pipeline

A small Python project that fetches 100 products from DummyJSON, validates each
record with six rules, and writes the results to three JSON files. An optional
Streamlit dashboard visualizes the results.

## Structure

```text
api-data-validation/
├── main.py               # runs fetch → inspect → validate → export → summary
├── config.py             # API URL, timeout, paths, logging
├── requirements.txt
├── test_validator.py     # 17 manual tests for the validation rules
├── streamlit_app.py      # optional dashboard (reads data/*.json only)
├── data/                 # generated at runtime
│   ├── raw_records.json
│   ├── good_records.json
│   └── bad_records.json
└── src/
    ├── extractor.py      # GET request + response checks
    ├── inspector.py      # prints field/type/missing/null report
    ├── validator.py      # six rules, duplicate IDs, classification
    └── exporter.py       # UTF-8 JSON writing
```

## Setup and run

From `api-data-validation/`:

```powershell
python -m pip install -r requirements.txt
python main.py
```

The pipeline calls `https://dummyjson.com/products?limit=100` with a 10-second
timeout. Exit code is `0` on success and `1` on a fetch or write failure.

Optional dashboard (run the pipeline first):

```powershell
streamlit run streamlit_app.py
```

It opens `http://localhost:8501` and has four tabs: Overview, Valid products,
Invalid records, and Data quality. It never calls the API or modifies the
output files.

## Validation rules

Every record must pass all six:

| Rule | Requirement |
|---|---|
| Positive ID | `id` is a positive integer (booleans rejected) |
| Unique ID | No duplicate IDs; the first occurrence is kept |
| Title | Non-empty string (whitespace-only rejected) |
| Price | Numeric and `>= 0` (booleans and numeric strings rejected) |
| Rating | Between `0` and `5`, inclusive |
| Stock | Non-negative integer (`5.0` rejected) |

Missing fields are handled safely, all failed rules are collected per record,
and original API records are never modified. Optional fields such as `brand`
are not required.

## Output files

| File | Contents |
|---|---|
| `data/raw_records.json` | The original 100 API records |
| `data/good_records.json` | Records that passed every rule |
| `data/bad_records.json` | `{"record": ..., "errors": [...]}` for each failure |

All files are UTF-8 JSON arrays with `indent=2`.

## Actual result

```text
Total records fetched: 100
Valid records: 100
Invalid records: 0
Check: valid + invalid = 100 (expected 100)
```

`bad_records.json` is `[]` because all real DummyJSON records currently pass
all six rules. The project does **not** fabricate or modify API data to create
failures. Instead, `test_validator.py` proves the rejection logic with separate
hand-made records.

## Testing

```powershell
python test_validator.py
```

Result: **all 17 tests pass** (boundaries, missing fields, booleans, bad types,
duplicates, multiple errors, and non-mutation).

The output files were also verified: all parse as valid JSON, `raw == good`,
`100 + 0 = 100`, re-validation gives 100 good / 0 bad, and `raw_records.json`
matches the live API exactly. The dashboard rendered with 0 exceptions and its
server returned HTTP 200.

## Notes

- `src/init.py` from the prompt is implemented as `src/__init__.py`, the normal
  package marker.
- The core pipeline uses only `requests`, `json`, `pathlib`, `logging`, and
  built-ins. The optional dashboard adds `streamlit` and `pandas`.
