"""Run both policies on fresh stores and print a reproducible Markdown report."""
import argparse
import json
import os
from pathlib import Path
from statistics import mean

from agent.models import openai_model, replay
from eval.trajectory_eval import evaluate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--traces", type=Path, help="Write both runs for each case as JSONL")
    parser.add_argument("--input-rate", type=float, help="USD per million input tokens")
    parser.add_argument("--output-rate", type=float, help="USD per million output tokens")
    args = parser.parse_args()
    if args.live and not os.getenv("OPENAI_API_KEY"):
        parser.error("Live evaluation requires OPENAI_API_KEY")
    if (args.input_rate is None) != (args.output_rate is None):
        parser.error("Supply both token prices together")
    cases = Path(__file__).with_name("scenarios.jsonl").read_text().splitlines()
    rows = []
    for line in cases:
        case = json.loads(line)
        model = openai_model if args.live else replay
        rows.append((case["id"], evaluate(case, model, False), evaluate(case, model, True)))
    if args.traces:
        args.traces.write_text("".join(json.dumps({"case": i, "baseline": a, "recovery": b}) + "\n"
                                       for i, a, b in rows), encoding="utf-8")
    print("Model:", os.getenv("OPENAI_MODEL", "gpt-4o-mini") if args.live else "offline replay")
    print("\n| Scenario | Baseline | Recovery | Recovery trajectory | Steps B/R | Input/output tokens B+R | USD B+R |")
    print("|---|---|---|---|---:|---:|---:|")
    mark = {True: "Pass", False: "Fail"}
    for name, base, repaired in rows:
        inp, out = [sum(r["usage"][key] for r in (base, repaired))
                    for key in ("prompt_tokens", "completion_tokens")]
        cost = "0" if not args.live else "unpriced"
        if args.input_rate is not None:
            cost = f"{(inp * args.input_rate + out * args.output_rate) / 1e6:.6f}"
        print(f"| {name} | {mark[base['success']]} | {mark[repaired['success']]} | "
              f"{mark[repaired['trajectory']]} | {base['steps']}/{repaired['steps']} | {inp}/{out} | {cost} |")
    for index, label in [(1, "Baseline"), (2, "Recovery")]:
        runs = [r[index] for r in rows]
        print(f"\n{label}: {sum(r['success'] for r in runs)}/{len(runs)} outcomes, "
              f"{sum(r['trajectory'] for r in runs)}/{len(runs)} expected trajectories, "
              f"{mean(r['steps'] for r in runs):.2f} mean steps.")
    return int(any(not (r["success"] and r["trajectory"]) for _, _, r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
