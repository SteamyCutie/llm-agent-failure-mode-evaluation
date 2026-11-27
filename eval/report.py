"""Run both policies on fresh stores and print a reproducible Markdown report."""
import argparse
import json
import os
import sys
from pathlib import Path

from agent.models import endpoint, openai_model, replay
from eval.trajectory_eval import evaluate


def report(rows, model_label, input_rate=None, output_rate=None):
    def cost(inp, out):
        if input_rate is None:
            return "unpriced"
        return f"{(inp * input_rate + out * output_rate) / 1e6:.6f}"

    print(f"# {model_label}\n")
    print("| Policy | Outcomes | Trajectories | Total turns | Mean turns | Input tokens | Output tokens | API USD |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for index, label in [(1, "Baseline"), (2, "Recovery")]:
        runs = [r[index] for r in rows]
        n = len(runs)
        turns = sum(r["steps"] for r in runs)
        inp = sum(r["usage"]["prompt_tokens"] for r in runs)
        out = sum(r["usage"]["completion_tokens"] for r in runs)
        print(f"| {label} | {sum(r['success'] for r in runs)}/{n} | {sum(r['trajectory'] for r in runs)}/{n} "
              f"| {turns} | {turns / n:.2f} | {inp} | {out} | {cost(inp, out)} |")
    print("\n| Scenario | Policy | Outcome | Trajectory | Terminal status | Turns | Input | Output | API USD |")
    print("|---|---|---|---|---|---:|---:|---:|---:|")
    mark = {True: "Pass", False: "Fail"}
    for name, base, recovery in rows:
        for policy, r in [("Baseline", base), ("Recovery", recovery)]:
            inp, out = r["usage"]["prompt_tokens"], r["usage"]["completion_tokens"]
            print(f"| {name} | {policy} | {mark[r['success']]} | {mark[r['trajectory']]} | {r['status']} "
                  f"| {r['steps']} | {inp} | {out} | {cost(inp, out)} |")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--traces", type=Path, help="Write both runs for each case as JSONL")
    parser.add_argument("--input-rate", type=float, help="USD per million input tokens")
    parser.add_argument("--output-rate", type=float, help="USD per million output tokens")
    args = parser.parse_args()
    if args.live:
        try:
            endpoint()
        except RuntimeError as exc:
            parser.error(str(exc))
    if (args.input_rate is None) != (args.output_rate is None):
        parser.error("Supply both token prices together")
    cases = Path(__file__).with_name("scenarios.jsonl").read_text().splitlines()
    rows = []
    for line in cases:
        case = json.loads(line)
        model = openai_model if args.live else replay
        rows.append((case["id"], evaluate(case, model, False), evaluate(case, model, True)))
        if args.live:
            print(f"{len(rows)}/{len(cases)} {case['id']}", file=sys.stderr, flush=True)
    if args.traces:
        args.traces.write_text("".join(json.dumps({"case": i, "baseline": a, "recovery": b}) + "\n"
                                       for i, a, b in rows), encoding="utf-8")
    label = "Live LLM — " + os.getenv("OPENAI_MODEL", "gpt-4o-mini") if args.live else "Offline replay"
    report(rows, label, args.input_rate if args.live else 0, args.output_rate if args.live else 0)
    return int(any(not (r["success"] and r["trajectory"]) for _, _, r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
