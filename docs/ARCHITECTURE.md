# Architecture

```text
raw CSV
  -> robust CSV reader
  -> channel inference
  -> cleaning
  -> time-domain analysis
  -> frequency analysis
  -> anomaly detection
  -> rainflow counting
  -> report writer
```

## Boundaries

- `reader.py` handles messy CSV input.
- `channels.py` infers time and sensor channels.
- `cleaning.py` produces cleaned series and records cleaning actions.
- `analysis.py` computes statistics and frequency peaks.
- `rainflow.py` performs fatigue cycle counting.
- `report.py` writes Markdown, HTML, and optional PDF reports.

The pipeline is deterministic. Reports should be reproducible from the same raw
CSV and package version.
