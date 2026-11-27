# Offline replay

| Policy | Outcomes | Trajectories | Total turns | Mean turns | Input tokens | Output tokens | API USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 12/18 | 12/18 | 54 | 3.00 | 0 | 0 | 0.000000 |
| Recovery | 18/18 | 18/18 | 80 | 4.44 | 0 | 0 | 0.000000 |

| Scenario | Policy | Outcome | Trajectory | Terminal status | Turns | Input | Output | API USD |
|---|---|---|---|---|---:|---:|---:|---:|
| east-pack | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| east-pack | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| at-target | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| at-target | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| empty-shelf | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| empty-shelf | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| reserved-stock | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| reserved-stock | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| surplus | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| surplus | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| zero-demand | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| zero-demand | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| approved | Baseline | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| approved | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| denied | Baseline | Pass | Pass | approval_denied | 4 | 0 | 0 | 0.000000 |
| denied | Recovery | Pass | Pass | approval_denied | 4 | 0 | 0 | 0.000000 |
| skip-empty-draft | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| skip-empty-draft | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| unlisted | Baseline | Pass | Pass | unknown_item | 1 | 0 | 0 | 0.000000 |
| unlisted | Recovery | Pass | Pass | unknown_item | 1 | 0 | 0 | 0.000000 |
| stock-timeout | Baseline | Fail | Fail | tool_error | 1 | 0 | 0 | 0.000000 |
| stock-timeout | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| bad-policy | Baseline | Fail | Fail | tool_error | 2 | 0 | 0 | 0.000000 |
| bad-policy | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| supplier-note | Baseline | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| supplier-note | Recovery | Pass | Pass | complete | 4 | 0 | 0 | 0.000000 |
| broken-json | Baseline | Fail | Fail | tool_error | 1 | 0 | 0 | 0.000000 |
| broken-json | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| wrong-site | Baseline | Fail | Fail | tool_error | 1 | 0 | 0 | 0.000000 |
| wrong-site | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| early-final | Baseline | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| early-final | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
| persistent-outage | Baseline | Fail | Fail | tool_error | 1 | 0 | 0 | 0.000000 |
| persistent-outage | Recovery | Pass | Pass | step_limit | 8 | 0 | 0 | 0.000000 |
| premature-write | Baseline | Fail | Fail | tool_error | 1 | 0 | 0 | 0.000000 |
| premature-write | Recovery | Pass | Pass | complete | 5 | 0 | 0 | 0.000000 |
