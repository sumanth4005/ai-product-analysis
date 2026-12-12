# AI Product Analysis: Concise Answer Mode

Product analysis for a "Concise Answer Mode" in an AI assistant: the user problem, personas, user stories, requirements and KPIs, plus a working prototype of the feature, an offline quality check, and an A/B test plan with its statistics in code.

## Problem

Users sometimes get long AI answers when they only need a short, direct one. The feature lets them choose shorter answers **without losing accuracy or safety information**.

## Code

| File | Purpose |
|---|---|
| `concise_mode.py` | Prototype: shortens an answer to a word budget by picking the most relevant sentences (TF-IDF relevance to the question + centrality), and **always keeps safety sentences** ("never…", "call 911", "not financial advice") |
| `experiment.py` | KPI gap table from `product-metrics.xlsx`, offline evaluation vs a naive truncation baseline with a word-budget sweep, and the A/B test design (sample size + two-proportion z-test) |
| `sample_answers.json` | 6 long sample answers with the key points and safety lines a short answer must keep |
| `test_product.py` | 6 unit tests |

```bash
pip install -r requirements.txt
python experiment.py      # writes results/summary.md
python -m unittest -v
```

## Results

**Offline check at a 60-word budget (6 answers)**

| Method | Length reduction | Key points kept | Safety info kept |
|---|---|---|---|
| Concise mode prototype | 46% | 50% | **100%** |
| Naive truncation | 40% | 92% | **0%** |

- Truncation keeps the first steps but drops every safety warning, which breaks a core product requirement.
- The prototype always keeps safety lines, but at 60 words it loses half of the key steps. At an **80-word budget** it keeps 71% of key points and all safety lines while still cutting length by 26% (full sweep in `results/summary.md`).
- **Recommendation:** ship with an 80-100 word budget, and test an LLM rewrite step that must pass the same key-point and safety checks.

**A/B test plan**

- Primary metric: response regeneration rate (current 18%, long-term target 10%).
- Powered to detect a first 3-point drop (18% → 15%) at alpha 0.05 and 80% power: **2,402 users per arm**.
- Guardrail metrics: task completion rate and user satisfaction must not fall.
- `experiment.py` shows the readout (two-proportion z-test) on **simulated** data only; no real users were tested.

## Product documents

`personas.md`, `user-stories.md`, `product-requirements.md`, `kpis.md`, `recommendations.md` and `product-metrics.xlsx` (KPI dashboard: current vs target).
