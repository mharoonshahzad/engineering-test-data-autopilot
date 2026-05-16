# Contributing

Keep analysis traceable. The output report should always show the raw source,
cleaning actions, detected channels, and warnings.

## Local Checks

```bash
python3 -m unittest discover -s tests
ruff check .
```

## Engineering Rules

- Do not silently change units.
- Do not hide anomalies behind smoothing.
- Keep raw and cleaned data separate.
- Make every automated threshold visible in reports.
- Prefer deterministic algorithms over model-generated decisions.
