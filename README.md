# Épena flood and healthcare accessibility, 2026

Aggregate reproducibility materials for **Flood exposure and disruption of healthcare access in the Congo Basin: the 2026 Épena floods**.

The data table contains research-team-confirmed summaries and administrative counts supplied with the manuscript, with provenance and documentation notes. The script recalculates rainfall contrasts, classification metrics, paired access transitions, consultation comparisons and referral completion from these summaries. The adjusted consultation rate ratio and spatial uncertainty intervals are team-reported estimates and are not recalculated by this workflow. No individual records are included. The original satellite processing and accessibility models are outside the scope of this aggregate workflow.

## Run

```bash
python -m pip install -r requirements.txt
python scripts/reproduce.py
```

The script creates `outputs/derived_metrics.csv` and three figures in PNG and SVG formats. Wilson intervals describe binomial proportions without accounting for clustering or sampling weights. No patient-level data are generated or released. No reuse license has been assigned pending author/institutional approval.
