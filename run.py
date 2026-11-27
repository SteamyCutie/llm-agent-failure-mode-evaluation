import argparse
import json
import sys
from contextlib import closing
from pathlib import Path

from agent.loop import run
from agent.models import openai_model, replay
from tools.implementations import Store


def confirm(site, sku, units):
    if not sys.stdin.isatty():
        return False
    return input(f"Save a local draft for {units} units of {sku} at {site}? Type yes: ") == "yes"


def main():
    parser = argparse.ArgumentParser(description="Warehouse replenishment analyst")
    parser.add_argument("action", choices=["recommend", "draft"])
    parser.add_argument("site", choices=["east", "west"])
    parser.add_argument("sku")
    parser.add_argument("--live", action="store_true", help="Use a live OpenAI-compatible tool-calling model")
    args = parser.parse_args()
    directory = Path(".agent")
    directory.mkdir(exist_ok=True)
    store = Store(directory / "drafts.sqlite3")
    with closing(store.db):
        try:
            result = run({"action": args.action, "site": args.site, "sku": args.sku},
                         openai_model if args.live else replay, store, confirm)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(result["status"] != "complete")


if __name__ == "__main__":
    raise SystemExit(main())
