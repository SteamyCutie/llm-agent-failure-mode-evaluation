# LLM Agent with Tools and Failure-Mode Evaluation

A Python inventory analyst that answers “How many units should this warehouse replenish?” and can save a draft for human review. For example, the east warehouse has 17 bolts, five reserved, and a target of 22 available. The agent reads the stock and supplier policy, calculates the ten-unit shortfall, and checks its final answer against those observations.

## Run it

Python 3.10+ and the standard library are sufficient. From the repository root:

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python run.py recommend east BOLT
python run.py draft west PUMP
python -m eval.report
```

By default a deterministic planner exercises the tools offline. Add `--live` to use native function calling through the OpenAI Chat Completions interface. For hosted OpenAI, set `OPENAI_API_KEY` in your shell and optionally set `OPENAI_MODEL` (default `gpt-4o-mini`). To run locally, point `OPENAI_BASE_URL` at a loopback server and set `OPENAI_MODEL` to its served name.

```sh
python run.py recommend east BOLT --live
python -m eval.report --live --traces live-traces.jsonl
```

The live benchmark makes **two runs per scenario**. Supply `--input-rate` and `--output-rate` in USD per million tokens to estimate spend using your model's rates. The simple estimate treats all prompt tokens at one price. The trace file contains model outputs, tool arguments, observations and token usage.

## Architecture

```mermaid
flowchart LR
    CLI[CLI task and scope] --> Loop[Bounded agent loop]
    Loop --> Model[Live LLM or replay planner]
    Model -->|function call and purpose| Gate[Argument and scope checks]
    Gate --> Reads[Read inventory and policy]
    Gate --> Calc[Calculate pack quantity]
    Gate --> Approval[Operator approval]
    Approval --> DB[(SQLite drafts)]
    Reads --> Memory[Validated observations and working memory]
    Calc --> Memory
    DB --> Memory
    Memory --> Loop
    Model -->|final answer| Verify[Verify quantity and draft ID]
    Verify -->|incomplete or incorrect| Loop
```

Each turn records the selected tool, its stated purpose and its result, or the final answer. Conversation history stays available to the model. Validated numeric fields and the draft ID form the execution state. The calculator needs both reads. A draft requires a positive quantity, the original task's write scope, and a separate terminal confirmation. Repeated saves reuse the same SQLite row in `.agent/drafts.sqlite3`. The CLI denies writes in a noninteractive session.

## Offline replay evaluation

The benchmark runs each case against a fresh database. Both configurations use the same model, tools and verifier. The baseline stops at the first tool error. The recovery configuration returns the error to the planner, allowing another attempt within eight turns.

| Offline replay metric | Stop on tool error | Allow recovery |
|---|---:|---:|
| Expected outcome and side effects | 12/18 (66.7%) | 18/18 (100%) |
| Expected tool trajectory | 12/18 | 18/18 |
| Mean model turns, including final answer | 3.00 | 4.44 |
| API tokens / cost | 0 / $0 | 0 / $0 |

Success checks the terminal status, quantity, draft ID, approval requests and database contents. Trajectory scoring also checks tool order and step count against the case's reference path. Independent inventory and policy reads may switch places. For the permanent outage, the expected outcome is a bounded stop with no write. Full results are in the [scenario report](eval/results.md). Run `python -m eval.report --traces replay.jsonl` to inspect every decision.

## Live LLM evaluation

Qwen2.5-1.5B-Instruct (Q4_K_M) ran locally through llama.cpp. The model selected its own tools on all 36 runs, subject to the same scenario fault injections as replay. Each policy saw all 18 scenarios once. The scenario definitions, expected trajectories, approval fixtures and eight-turn limit were unchanged from the checkpoint.

| Live metric | Stop on tool error | Allow recovery |
|---|---:|---:|
| Expected outcome and side effects | 0/18 | 4/18 |
| Expected trajectory | 0/18 | 0/18 |
| Total turns (mean per scenario) | 19 (1.06) | 141 (7.83) |
| Input tokens | 12,674 | 112,849 |
| Output tokens | 1,156 | 6,508 |
| Estimated API fee, local inference | $0 | $0 |

Fifteen baseline runs ended when the agent received multiple calls in a single turn. The three other runs attempted to draft before obtaining the inputs. Recovery reached four expected outcomes: a nine-unit recommendation, a denied draft, an unknown-item stop and a bounded stop during a persistent outage. Only the first of these is a completed recommendation. The extra turns caused all four to miss the trajectory target. The live run incurred no metered API fees; compute and electricity are excluded.

### Examples from the live traces

| Scenario | Observed recovery turns | Grading result |
|---|---|---|
| [Empty shelf](eval/live-traces.jsonl#L3) | Turns 1–4 proposed inventory and policy together. Both were rejected each time. Turns 5–8 read inventory, read policy, calculated nine units and returned the verified JSON. | Outcome passed in eight turns; expected trajectory took four. |
| [Denied draft](eval/live-traces.jsonl#L8) | The first draft lacked inputs. After two more rejected turns, the model read inventory and policy, calculated four units, tried to finalize without approval, then called draft. The operator fixture denied it. | Outcome passed. No draft was saved. |
| [Inventory timeout](eval/live-traces.jsonl#L11) | The first valid inventory call timed out on turn 5. The model returned a retry-later message, read policy and tried to calculate without inventory. | Outcome and trajectory failed at the cap. The baseline stopped before the timeout could be injected. |

The [live scenario report](eval/live-results.md) gives success, trajectory, steps, input/output tokens and estimated cost for **each policy on each case**. The [raw traces](eval/live-traces.jsonl) include rejected proposals and model outputs before fault injection. See the [model settings and reproduction commands](eval/live-method.md). The [offline report](eval/results.md) remains the deterministic control.

## Failure modes and limits

- A malformed argument, wrong warehouse, premature write or invalid numeric observation produces a tool error. A final quantity inconsistent with memory sends the model back for repair.
- A supplier note containing instructions is stripped when the inventory response is projected onto its numeric fields. This test covers that structured interface. A future free-text tool would need its own controls.
- An outage can consume the full step budget. Provider errors end the run with a diagnostic. Draft approval belongs to the operator, and denial ends the task immediately.
- The catalog is a fixed six-item teaching dataset. The recommendation uses lead-time demand plus a buffer and rounds up to the next supplier pack. It assumes the inputs remain current throughout a run.
- An incomplete or multi-call proposal executes no tool. The trace preserves the proposal. Baseline stops with a tool error; recovery requests one complete call and counts the rejected turn toward the same eight-turn limit.

Project brief: [Dataskew — LLM Agent with Tools and Failure-Mode Evaluation](https://dataskew.io/projects/ai-engineering-llm-agent/).
