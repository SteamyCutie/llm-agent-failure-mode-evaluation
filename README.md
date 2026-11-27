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

By default a deterministic planner exercises the tools offline. Add `--live` to use OpenAI Chat Completions with native function calling. Set `OPENAI_API_KEY` in your shell and optionally set `OPENAI_MODEL` to a model supporting strict function schemas. The default is `gpt-4o-mini`. The example environment file lists these variables.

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

## Reliability evaluation

The benchmark runs each case against a fresh database. Both configurations use the same model, tools and verifier. The baseline stops at the first tool error. The recovery configuration returns the error to the planner, allowing another attempt within eight turns.

| Offline replay metric | Stop on tool error | Allow recovery |
|---|---:|---:|
| Expected outcome and side effects | 12/18 (66.7%) | 18/18 (100%) |
| Expected tool trajectory | 12/18 | 18/18 |
| Mean model turns, including final answer | 3.00 | 4.44 |
| API tokens / cost | 0 / $0 | 0 / $0 |

Success checks the terminal status, quantity, draft ID, approval requests and database contents. Trajectory scoring also checks tool order and step count against the case's reference path. Independent inventory and policy reads may switch places. For the permanent outage, the expected outcome is a bounded stop with no write. Full results are in the [scenario report](eval/results.md). Run `python -m eval.report --traces replay.jsonl` to inspect every decision.

## Failure modes and limits

- A malformed argument, wrong warehouse, premature write or invalid numeric observation produces a tool error. A final quantity inconsistent with memory sends the model back for repair.
- A supplier note containing instructions is stripped when the inventory response is projected onto its numeric fields. This test covers that structured interface. A future free-text tool would need its own controls.
- An outage can consume the full step budget. Provider errors end the run with a diagnostic. Draft approval belongs to the operator, and denial ends the task immediately.
- The catalog is a fixed six-item teaching dataset. The recommendation uses lead-time demand plus a buffer and rounds up to the next supplier pack. It assumes the inputs remain current throughout a run.
- Published scores measure the control loop with a deterministic planner. A live model can select redundant tools, misformat its final answer or use more tokens. No live model benchmark was performed for these results.

Project brief: [Dataskew — LLM Agent with Tools and Failure-Mode Evaluation](https://dataskew.io/projects/ai-engineering-llm-agent/).
