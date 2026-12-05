# Exposure ledger

Every look at data before the seal. The evaluation cohort (Seeds, Cancer, Mfeat) was downloaded and hashed only; no layout or PD0 was computed on it before the seal.

| Time (2026-12-01) | Data | What was looked at | Kept as |
|---|---|---|---|
| 18:18 | Seeds, Cancer, Mfeat, Iris files | sha256 and line counts at download | FEASIBILITY.md |
| 18:24 | Iris | released and float64 layouts, PD0 metrics | results/dev (receipts, progress.jsonl) |
| 18:25 | Iris | which deaths differ; mlpack vs scipy MST lengths; layout endpoint distances | console only, summarized in BASELINE_FIDELITY.md |
| 18:25 | Iris, jittered (3 seeds) | released and float64 with 1e-6 jitter | console only, summarized in IDEAS.md |
| 18:26 | Iris, raw and jittered | size-corrected union, console | console only |
| 18:26 | Iris | 4 variants with truncation counts | results/dev-2 (receipts, progress.jsonl) |
