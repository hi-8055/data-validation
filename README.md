# API Data Validation Pipeline

A beginner-friendly Python project that:

1. fetches product records from a free public API;
2. inspects the returned JSON;
3. validates every record with six rules;
4. separates valid and invalid records;
5. saves the results into three readable JSON files;
6. visualizes the results in an optional Streamlit dashboard.

The core pipeline deliberately uses simple functions instead of classes and
avoids unnecessary frameworks. It is meant to be read and learned from.

---

## Project architecture

```text
api-data-validation/
├── main.py
├── config.py
├── requirements.txt
├── README.md
├── test_validator.py          # manual tests for the validation rules
├── streamlit_app.py           # optional dashboard (reads data/*.json)
├── data/                      # output folder (created/used at runtime)
│   ├── raw_records.json
│   ├── good_records.json
│   └── bad_records.json
└── src/
    ├── __init__.py
    ├── extractor.py
    ├── inspector.py
    ├── validator.py
    └── exporter.py
```

### What each file does

| File | Responsibility |
|---|---|
| `main.py` | Runs the pipeline in order: fetch → inspect → validate/classify → export → summary. Returns exit code 0 on success or 1 on a known failure. |
| `config.py` | Stores the API URL, timeout, minimum record count, output paths, and logging settings. |
| `src/extractor.py` | Sends the GET request, handles network/HTTP/JSON errors, checks the response shape, and enforces at least 100 records. |
| `src/inspector.py` | Prints the record count, field names, type/missing/null information, two sample records, and data-quality observations. It does not reject records. |
| `src/validator.py` | Contains one check function per rule, the duplicate-ID set logic, `validate_records()` classification, and per-rule counting. |
| `src/exporter.py` | Creates `data/` when needed and writes JSON with indentation and UTF-8 encoding. Catches file-writing errors. |
| `test_validator.py` | Uses hand-made valid and invalid records to test every rule, duplicate IDs, multiple errors, booleans, and non-mutation. |
| `streamlit_app.py` | Optional dashboard. Reads the three JSON files and shows metrics, charts, filters, a CSV download, a product inspector, and a labeled demo of invalid records. |

---

## API source and endpoint

- **API:** DummyJSON
- **Endpoint:** `https://dummyjson.com/products?limit=100`
- **Method:** `GET`
- **Library:** `requests`

When this project was verified, the endpoint returned:

| Item | Result |
|---|---|
| HTTP status | `200` |
| Products returned | `100` |
| API-reported total | `194` |
| `skip` | `0` |
| `limit` | `100` |

The project fetches one page of 100 records. Pagination is not used because
the assignment requires at least 100 records and the specified endpoint
returns exactly 100.

---

## Installation

Requirements:

- Python 3 (this project was tested with Python 3.14.10)
- `pip`

From the `api-data-validation/` folder:

```powershell
python -m pip install -r requirements.txt
```

`requirements.txt` contains the pipeline and dashboard dependencies:

```text
requests==2.34.2
streamlit==1.68.0
pandas==3.1.2
```

A virtual environment is optional. If you prefer one:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

---

## How to run

From the `api-data-validation/` folder:

```powershell
python main.py
```

The program writes its results to:

```text
data/raw_records.json
data/good_records.json
data/bad_records.json
```

It prints the inspection report and final summary to the console. The process
exit code is `0` on success and `1` if the API call or a file write fails.

---

## Streamlit dashboard

The optional dashboard visualizes the files created by the pipeline. It reads
`data/raw_records.json`, `data/good_records.json`, and `data/bad_records.json`;
it does not call the API or modify the outputs.

Run the pipeline first, then start the dashboard:

```powershell
python main.py
streamlit run streamlit_app.py
```

Streamlit opens a local page, normally at `http://localhost:8501`.

Dashboard tabs:

| Tab | What it shows |
|---|---|
| Overview | Total/valid/invalid/pass-rate metrics; rejections by rule; top categories and brands; price and rating distributions; a price-vs-rating scatter chart. |
| Valid products | Category, brand, price, rating, and in-stock filters; a sortable table; a filtered CSV download; a JSON inspector for one product. |
| Invalid records | The real invalid records (empty for the current API data) plus a clearly labeled demo using hand-made records. |
| Data quality | Field presence/missing/null/type table, optional-field observations, mixed-type fields, nested fields, and non-ASCII counts. |

The sidebar shows the API URL, output folder, file modification times, and a
**Reload data** button. If the JSON files are missing, the app explains how to
run `python main.py` instead of failing silently.

> The dashboard adds Streamlit and pandas. These are an optional extension
> requested for visualization; the core assignment pipeline still uses only
> the original libraries.

---

## Validation rules

Every record must pass all six rules.

| Rule | What it checks | Details |
|---|---|---|
| Positive ID | `id` is a positive integer | Booleans, floats, and strings are rejected |
| Unique ID | No two records share an ID | The first occurrence is kept; later duplicates are rejected |
| Title present | `title` is a non-empty string | Whitespace-only titles such as `"   "` are rejected |
| Valid price | `price` is numeric and `>= 0` | `int` and `float` are accepted; booleans and numeric strings are rejected |
| Rating range | `rating` is between `0` and `5` | Both endpoints are inclusive |
| Valid stock | `stock` is an integer and `>= 0` | `0` is valid; `5.0` is rejected because it is not an integer |

Important behaviour:

- **Missing fields are safe.** Checks use `record.get(...)`, so a missing field
  becomes `None` and fails its rule instead of raising `KeyError`.
- **Booleans are not numbers.** In Python, `True` and `False` are technically
  integers. The helper functions explicitly reject them.
- **All errors are collected.** A bad record gets every failed rule, not just
  the first one.
- **Duplicate IDs use a set.** The validator keeps a Python `set` of valid IDs
  seen so far.
- **Records are not modified.** Validation only reads the original API data.
- **Optional fields are not required.** For example, `brand` is missing from
  many products and is not part of the validation rules.

---

## Output files

| File | Contents |
|---|---|
| `data/raw_records.json` | The original 100 product records, exactly as returned by the API. |
| `data/good_records.json` | Records that passed every validation rule. |
| `data/bad_records.json` | Records that failed one or more rules, each with its original data and a list of reasons. |

All three files are JSON arrays with `indent=2` and UTF-8 encoding.

A bad record uses this shape:

```json
[
  {
    "record": {
      "id": 15,
      "title": "",
      "price": -10,
      "rating": 4.0,
      "stock": 5
    },
    "errors": [
      "Product title must not be missing or empty",
      "Product price must be a non-negative number"
    ]
  }
]
```

> This example is from the manual validation tests, not from the real API.
> The real DummyJSON data is not changed to manufacture failures.

---

## Example execution output

This is an abridged version of the actual run. The two full sample records
printed by the inspector are omitted for length.

```text
INFO: Starting API data validation pipeline
INFO: Fetching products from https://dummyjson.com/products?limit=100
INFO: Fetched 100 product records

=== DATA INSPECTION ===
Total records: 100

Field names:
  availabilityStatus, brand, category, description, dimensions, discountPercentage, id, images, meta, minimumOrderQuantity, price, rating, returnPolicy, reviews, shippingInformation, sku, stock, tags, thumbnail, title, warrantyInformation, weight

Field types, missing counts, and null counts:
  availabilityStatus: str=100; missing=0; null=0
  brand: str=38; missing=62; null=0
  category: str=100; missing=0; null=0
  description: str=100; missing=0; null=0
  dimensions: dict=100; missing=0; null=0
  discountPercentage: float=98, int=2; missing=0; null=0
  id: int=100; missing=0; null=0
  images: list=100; missing=0; null=0
  meta: dict=100; missing=0; null=0
  minimumOrderQuantity: int=100; missing=0; null=0
  price: float=100; missing=0; null=0
  rating: float=100; missing=0; null=0
  returnPolicy: str=100; missing=0; null=0
  reviews: list=100; missing=0; null=0
  shippingInformation: str=100; missing=0; null=0
  sku: str=100; missing=0; null=0
  stock: int=100; missing=0; null=0
  tags: list=100; missing=0; null=0
  thumbnail: str=100; missing=0; null=0
  title: str=100; missing=0; null=0
  warrantyInformation: str=100; missing=0; null=0
  weight: int=100; missing=0; null=0

Sample records (first 2):
  ... full JSON for products 1 and 2 omitted here ...

Possible data-quality observations:
  - 'brand' is missing from 62 record(s); do not assume it is always present.
  - 'discountPercentage' has multiple types (float, int).

Note: nested object/list fields are shown by container type only; the validation rules check top-level fields.
INFO: Validation complete: 100 valid, 0 invalid
INFO: Saved ...\api-data-validation\data\raw_records.json
INFO: Saved ...\api-data-validation\data\good_records.json
INFO: Saved ...\api-data-validation\data\bad_records.json

=== SUMMARY ===
Total records fetched: 100
Valid records: 100
Invalid records: 0

Records rejected by each validation rule:
  Product ID must be a positive integer: 0
  Product ID must be unique: 0
  Product title must not be missing or empty: 0
  Product price must be a non-negative number: 0
  Product rating must be between 0 and 5: 0
  Product stock must be a non-negative integer: 0
  (A record can be counted under more than one rule.)

Output files:
  ...\api-data-validation\data\raw_records.json [written]
  ...\api-data-validation\data\good_records.json [written]
  ...\api-data-validation\data\bad_records.json [written]

Check: valid + invalid = 100 (expected 100)
INFO: Pipeline finished successfully
```

---

## Why is `bad_records.json` empty?

The real DummyJSON products currently pass all six required rules, so the
honest result is:

```text
100 valid records + 0 invalid records = 100 fetched records
```

The project does **not** alter real API data or add extra rules to force
failures. Instead, `test_validator.py` uses separate, hand-made invalid records
to prove that the rejection logic works. This follows the assignment rule:
*"Do not artificially change real API data to create invalid records in the
final dataset."*

---

## Testing

Run the manual validator tests from the project root:

```powershell
python test_validator.py
```

Actual result:

```text
PASS: test_valid_record
PASS: test_boundary_values
PASS: test_missing_required_fields
PASS: test_missing_title
PASS: test_whitespace_title
PASS: test_negative_price
PASS: test_price_as_string
PASS: test_booleans_are_not_numbers
PASS: test_rating_above_five
PASS: test_negative_stock
PASS: test_float_stock
PASS: test_string_id
PASS: test_duplicate_ids
PASS: test_duplicate_when_first_record_has_other_error
PASS: test_multiple_errors_are_collected
PASS: test_optional_field_is_not_required
PASS: test_original_record_is_not_modified

All 17 tests passed.
```

The output files were also checked after the real run:

- all three files parsed as valid JSON;
- `raw_records.json` contained 100 records;
- `good_records.json` contained 100 records;
- `bad_records.json` contained 0 records;
- `raw == good` and `100 + 0 = 100`;
- re-validating every good record produced 100 good and 0 bad;
- `raw_records.json` matched the live API response exactly;
- a manually created bad record exported with its original data and two
  failure reasons.

### Dashboard checks

- `python -m compileall -q streamlit_app.py` passed.
- The data-loading, DataFrame, field-quality, histogram, and demo-record
  helpers were checked directly.
- Streamlit's `AppTest` rendered the page with **0 exceptions**:
  - metrics: 100 total, 100 valid, 0 invalid, 100% pass rate;
  - 7 Vega-Lite charts rendered;
  - filtering to the `beauty` category reduced the table from 100 to 5 products.
- `streamlit run streamlit_app.py --server.headless true --server.port 8599`
  started successfully and returned **HTTP 200**.

---

## Data-quality observations in the real dataset

The inspector found these characteristics:

1. **`brand` is optional.** It is present in 38 records and missing from 62.
   It is therefore not a required validation field.
2. **`discountPercentage` has mixed numeric types.** 98 values are `float` and
   2 are `int`. Both are numeric, so this is a type-consistency observation,
   not a rule failure.
3. **Some fields are nested.** `dimensions` and `meta` are objects; `images`,
   `reviews`, and `tags` are lists. The assignment's rules apply to top-level
   fields only.
4. **Four records contain non-ASCII characters.** The JSON files are written
   as UTF-8, so those characters are preserved. Console samples use
   `ensure_ascii=True` to avoid crashing on Windows `cp1252` output.

---

## Key Python concepts used

- **`requests.get()`** sends an HTTP GET request; `timeout` prevents waiting
  forever.
- **`response.raise_for_status()`** raises an error for 4xx/5xx HTTP responses.
- **`response.json()`** converts the JSON response body into Python lists and
  dictionaries.
- **`json.dump(..., indent=2)`** writes readable JSON files.
- **`pathlib.Path`** builds file paths and creates directories without
  hard-coding separators.
- **`try` / `except`** handles network, JSON, and file-writing errors.
- **`logging`** records pipeline status and errors; `print()` shows the
  human-readable report and summary.
- **A `set`** tracks product IDs already seen so duplicates can be detected.
- **`isinstance(value, int) and not isinstance(value, bool)`** avoids the
  common trap that `True` is an `int` in Python.
- **Collecting errors in a list** lets one bad record report several problems.
- **Streamlit** turns a Python script into an interactive page with metrics,
  charts, filters, and tables.
- **pandas DataFrames** make filtering, grouping, and chart-data preparation
  concise.

---

## Notes about the project structure

- The prompt's `src/init.py` is implemented as `src/__init__.py`, the normal
  Python package marker.
- `test_validator.py` and `streamlit_app.py` are the two files added beyond the
  requested structure. The first makes the manual validation tests
  reproducible; the second is the optional visualization requested later.
- The `data/` JSON files are generated by `main.py`; they are not pre-created
  with fake results.
- The core pipeline keeps the assignment's "use only" rule: `requests`, `json`,
  `pathlib`, `logging`, and Python built-ins. The optional dashboard adds
  `streamlit` and `pandas`.
