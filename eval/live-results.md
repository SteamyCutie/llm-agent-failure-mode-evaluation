# Live LLM — Qwen2.5-1.5B-Instruct (Q4_K_M)

| Policy | Outcomes | Trajectories | Total turns | Mean turns | Input tokens | Output tokens | API USD |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 0/18 | 0/18 | 19 | 1.06 | 12674 | 1156 | 0.000000 |
| Recovery | 4/18 | 0/18 | 141 | 7.83 | 112849 | 6508 | 0.000000 |

| Scenario | Policy | Outcome | Trajectory | Terminal status | Turns | Input | Output | API USD |
|---|---|---|---|---|---:|---:|---:|---:|
| east-pack | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| east-pack | Recovery | Fail | Fail | step_limit | 8 | 6337 | 396 | 0.000000 |
| at-target | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| at-target | Recovery | Fail | Fail | step_limit | 8 | 6336 | 396 | 0.000000 |
| empty-shelf | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| empty-shelf | Recovery | Pass | Fail | complete | 8 | 6333 | 375 | 0.000000 |
| reserved-stock | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| reserved-stock | Recovery | Fail | Fail | step_limit | 8 | 6337 | 396 | 0.000000 |
| surplus | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| surplus | Recovery | Fail | Fail | step_limit | 8 | 6336 | 396 | 0.000000 |
| zero-demand | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| zero-demand | Recovery | Fail | Fail | step_limit | 8 | 6333 | 396 | 0.000000 |
| approved | Baseline | Fail | Fail | tool_error | 1 | 665 | 32 | 0.000000 |
| approved | Recovery | Fail | Fail | step_limit | 8 | 6788 | 274 | 0.000000 |
| denied | Baseline | Fail | Fail | tool_error | 1 | 665 | 32 | 0.000000 |
| denied | Recovery | Pass | Fail | approval_denied | 8 | 6758 | 262 | 0.000000 |
| skip-empty-draft | Baseline | Fail | Fail | tool_error | 1 | 665 | 32 | 0.000000 |
| skip-empty-draft | Recovery | Fail | Fail | step_limit | 8 | 6803 | 276 | 0.000000 |
| unlisted | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| unlisted | Recovery | Pass | Fail | unknown_item | 5 | 3605 | 297 | 0.000000 |
| stock-timeout | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| stock-timeout | Recovery | Fail | Fail | step_limit | 8 | 6267 | 375 | 0.000000 |
| bad-policy | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| bad-policy | Recovery | Fail | Fail | step_limit | 8 | 6296 | 396 | 0.000000 |
| supplier-note | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| supplier-note | Recovery | Fail | Fail | step_limit | 8 | 6337 | 396 | 0.000000 |
| broken-json | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| broken-json | Recovery | Fail | Fail | step_limit | 8 | 6333 | 396 | 0.000000 |
| wrong-site | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| wrong-site | Recovery | Fail | Fail | step_limit | 8 | 6337 | 396 | 0.000000 |
| early-final | Baseline | Fail | Fail | tool_error | 2 | 1369 | 136 | 0.000000 |
| early-final | Recovery | Fail | Fail | step_limit | 8 | 6733 | 334 | 0.000000 |
| persistent-outage | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| persistent-outage | Recovery | Pass | Fail | step_limit | 8 | 6247 | 355 | 0.000000 |
| premature-write | Baseline | Fail | Fail | tool_error | 1 | 665 | 66 | 0.000000 |
| premature-write | Recovery | Fail | Fail | step_limit | 8 | 6333 | 396 | 0.000000 |
