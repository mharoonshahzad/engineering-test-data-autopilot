# Engineering Test Data Autopilot

Drop a raw sensor CSV and get a clean engineering report.

Engineering Test Data Autopilot is a zero-config pipeline for messy test bench
data: temperature, load, acceleration, strain, pressure, vibration, and similar
channels. It detects channels, cleans obvious data quality issues, runs time and
frequency analysis, flags anomalies, performs rainflow fatigue counting, and
writes a formatted report.

## Quickstart

```bash
cd engineering-test-data-autopilot
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

etda inspect examples/messy_test_bench.csv
etda analyze examples/messy_test_bench.csv --out runs/demo
```

Generated artifacts:

```text
runs/demo/
  cleaned.csv
  summary.json
  report.html
  report.md
```

Install optional PDF dependencies when you want a PDF report:

```bash
pip install -e ".[pdf]"
etda analyze examples/messy_test_bench.csv --out runs/demo --pdf --overwrite
```

Install the full scientific stack for larger real datasets:

```bash
pip install -e ".[full]"
```

The core pipeline has standard-library fallbacks for CI and lightweight use.

## What It Does

- Finds the real CSV header even when metadata rows exist above it.
- Detects delimiter, numeric channels, units, and likely time column.
- Classifies channels such as temperature, load, vibration, strain, pressure,
  speed, and voltage.
- Cleans missing samples, duplicate timestamps, spikes, and high-frequency noise.
- Computes statistics, RMS, drift, sample rate, and data quality warnings.
- Runs frequency analysis for evenly sampled channels.
- Flags anomalies using robust median absolute deviation thresholds.
- Performs rainflow cycle counting for fatigue-relevant channels.
- Generates Markdown/HTML reports and optional PDF reports.

## Commands

```bash
etda doctor
etda inspect raw_test_data.csv
etda analyze raw_test_data.csv --out runs/test_001
etda analyze raw_test_data.csv --out runs/test_001 --pdf --overwrite
```

## Real-World Use

Use this after a test bench, durability rig, thermal chamber, shaker table, or
instrumented prototype exports raw CSV data.

The tool does not replace engineering judgment. It helps engineers get from raw
data to a first-pass review package quickly and consistently.

## Engineering Guardrails

Before using the output for sign-off:

- verify sensor calibration,
- confirm units and channel names,
- review filtering assumptions,
- check sampling rate and aliasing,
- inspect anomalies against the physical test log,
- validate rainflow settings against your fatigue method,
- keep the original raw file with the generated report.

## Development

```bash
python3 -m unittest discover -s tests
ruff check .
```
