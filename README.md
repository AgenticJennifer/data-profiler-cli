# data-profiler-cli

Point it at a CSV. Get a structured profiling report: shape and nulls,
per-column distributions and outliers, data-quality red flags, and a
readable schema doc — all from one command.

Built around a four-phase methodology: **structural overview** (shape,
types, memory, nulls) → **column profiling** (distributions, cardinality,
outliers) → **quality assessment** (placeholder strings, sentinel values,
mixed types, numbers stored as strings) → **schema documentation**
(everything above rendered as Markdown).

Every phase outputs plain JSON-serializable dicts. The Markdown report is
the *last* step, not the source of truth — so you can use the profiling
logic programmatically (CI checks, notebooks, other tools) without ever
touching the CLI or the rendered text.

## Install

```bash
pip install -e .
# or just: pip install pandas
```

## Usage

```bash
python cli.py data.csv                      # print Markdown report to stdout
python cli.py data.csv --out report.md       # write Markdown to a file
python cli.py data.csv --json report.json    # also write the raw JSON report
```

## Example

Given this CSV (10 rows, deliberately messy — `tests/fixtures/sample.csv`):

```csv
id,name,age,signup_date,score,country,notes
1,Alice,29,2024-01-15,85.5,US,
2,Bob,34,2024-02-20,9999,US,N/A
3,Carla,-1,2024-03-11,72.3,CA,looks fine
...
```

Running `python cli.py tests/fixtures/sample.csv` produces:

```markdown
# Data Profile: sample.csv

## Structural Overview

- **Rows:** 10
- **Columns:** 7
- **Memory:** 2.4 KB
- **Total nulls:** 5
- **Duplicate rows:** 0

## Column Profiles

### `age`
- type: int64 (numeric)
- null: 0.0%
- range: -1.00 to 52.00, mean 32.90, median 33.50
- **outliers:** 1 (10.0%)

### `score`
- type: float64 (numeric)
- null: 0.0%
- range: 68.90 to 9999.00, mean 2065.61, median 85.50
- **outliers:** 2 (20.0%)

## Quality Assessment

**3 column(s) flagged:**

- **`age`**:
  - suspicious sentinel values: -1.0
- **`score`**:
  - suspicious sentinel values: 9999.0
- **`notes`**:
  - placeholder strings present: n/a, tbd, unknown
```

It caught a `-1` placeholder hiding in `age`, a `9999` sentinel hiding in
`score`, and string placeholders (`n/a`, `tbd`, `unknown`) buried in
`notes` — none of which show up in `df.describe()`.

## Why `keep_default_na=False` matters

By default, pandas silently converts strings like `"N/A"`, `"NA"`, and
`"null"` into real `NaN` values when reading a CSV — which means the
exact placeholder strings this tool exists to catch get erased before
the quality phase ever sees them. The CLI explicitly disables that
behavior. If you're calling the profiler functions directly on your own
DataFrame, make sure you've loaded your CSV the same way, or you'll miss
the thing you're profiling for.

## Run tests

```bash
pip install pandas pytest
pytest tests/ -v
```

16 tests, covering all four phases plus an end-to-end run against the
messy sample fixture. Two real bugs were caught and fixed while building
this against that fixture — a dtype-detection gap that missed columns
pandas classifies as native `str` instead of `object`, and a false
positive that misread date strings like `2024-01-15` as numeric after
naively stripping dashes. Both have regression tests now.

## License

MIT
