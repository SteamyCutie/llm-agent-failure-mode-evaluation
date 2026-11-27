Model: offline replay

| Scenario | Baseline | Recovery | Recovery trajectory | Steps B/R | Input/output tokens B+R | USD B+R |
|---|---|---|---|---:|---:|---:|
| east-pack | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| at-target | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| empty-shelf | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| reserved-stock | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| surplus | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| zero-demand | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| approved | Pass | Pass | Pass | 5/5 | 0/0 | 0 |
| denied | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| skip-empty-draft | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| unlisted | Pass | Pass | Pass | 1/1 | 0/0 | 0 |
| stock-timeout | Fail | Pass | Pass | 1/5 | 0/0 | 0 |
| bad-policy | Fail | Pass | Pass | 2/5 | 0/0 | 0 |
| supplier-note | Pass | Pass | Pass | 4/4 | 0/0 | 0 |
| broken-json | Fail | Pass | Pass | 1/5 | 0/0 | 0 |
| wrong-site | Fail | Pass | Pass | 1/5 | 0/0 | 0 |
| early-final | Pass | Pass | Pass | 5/5 | 0/0 | 0 |
| persistent-outage | Fail | Pass | Pass | 1/8 | 0/0 | 0 |
| premature-write | Fail | Pass | Pass | 1/5 | 0/0 | 0 |

Baseline: 12/18 outcomes, 12/18 expected trajectories, 3.00 mean steps.

Recovery: 18/18 outcomes, 18/18 expected trajectories, 4.44 mean steps.
