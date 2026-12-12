# Results

## KPI gaps (product-metrics.xlsx)

| metric                     |   current |   target | direction        | status            |    gap |
|:---------------------------|----------:|---------:|:-----------------|:------------------|-------:|
| Feature Adoption Rate      |      0.22 |     0.35 | higher is better | Needs Improvement |   0.13 |
| User Satisfaction          |      4.1  |     4.5  | higher is better | On Track          |   0.4  |
| Task Completion Rate       |      0.82 |     0.9  | higher is better | Needs Improvement |   0.08 |
| Response Regeneration Rate |      0.18 |     0.1  | lower is better  | Needs Improvement |   0.08 |
| Avg Response Length        |    520    |   250    | lower is better  | Needs Improvement | 270    |

## Offline check: Concise Answer Mode vs naive truncation (60-word budget, 6 long answers)

| method       |   length_reduction |   key_points_kept |   safety_kept |
|:-------------|-------------------:|------------------:|--------------:|
| concise_mode |              0.456 |             0.5   |             1 |
| truncate     |              0.398 |             0.917 |             0 |

| question                           |   length_reduction |   key_points_kept |   safety_kept |
|:-----------------------------------|-------------------:|------------------:|--------------:|
| How do I reset my router?          |               0.55 |              0.5  |             1 |
| What is a Roth IRA?                |               0.51 |              0.25 |             1 |
| How do I clean a laptop keyboard?  |               0.38 |              0.75 |             1 |
| What is two-factor authentication? |               0.48 |              0.75 |             1 |
| How should I back up my phone?     |               0.46 |              0.5  |             1 |
| How do I use a fire extinguisher?  |               0.36 |              0.25 |             1 |

## Word-budget sweep

|                       |   length_reduction |   key_points_kept |   safety_kept |
|:----------------------|-------------------:|------------------:|--------------:|
| (50, 'concise_mode')  |              0.538 |             0.417 |         1     |
| (50, 'truncate')      |              0.498 |             0.792 |         0     |
| (60, 'concise_mode')  |              0.456 |             0.5   |         1     |
| (60, 'truncate')      |              0.398 |             0.917 |         0     |
| (80, 'concise_mode')  |              0.264 |             0.708 |         1     |
| (80, 'truncate')      |              0.197 |             0.958 |         0.333 |
| (100, 'concise_mode') |              0.068 |             0.917 |         1     |
| (100, 'truncate')     |              0.037 |             1     |         1     |

## A/B test design

- Primary metric: response regeneration rate (current 18%, long-term target 10%).
- The test is powered for a smaller, realistic first improvement of 3 points (18% -> 15%).
- Users needed per arm to detect 18% -> 15% (alpha 0.05, power 0.8): **2,402**
- Guardrails: task completion rate and user satisfaction must not drop.

Readout on **simulated** data (seeded), to show the analysis:

- Control regeneration: 18.7%, Concise mode: 14.6%, z = -3.84, p = 0.0001
