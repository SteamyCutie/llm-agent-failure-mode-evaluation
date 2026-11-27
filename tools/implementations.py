"""Read a warehouse snapshot, compute a recommendation and persist approved drafts."""
import json
import sqlite3
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "data" / "catalog.json"


class Store:
    def __init__(self, database):
        self.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        self.db = sqlite3.connect(database)
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS drafts "
                            "(id TEXT PRIMARY KEY, site TEXT, sku TEXT, units INTEGER)")

    def row(self, site, sku):
        try:
            return self.catalog[site][sku]
        except KeyError:
            raise ValueError("unknown_item") from None


def inventory(store, site, sku):
    row = store.row(site, sku)
    return {key: row[key] for key in ("onHand", "reserved")}


def policy(store, site, sku):
    row = store.row(site, sku)
    return {key: row[key] for key in ("dailyDemand", "leadDays", "buffer", "pack")}


def calculate(memory):
    stock, rule = memory["inventory"], memory["policy"]
    available = stock["onHand"] - stock["reserved"]
    target = rule["dailyDemand"] * rule["leadDays"] + rule["buffer"]
    pack = rule["pack"]
    return {"units": (max(0, target - available) + pack - 1) // pack * pack}


def draft(store, site, sku, units):
    identifier = f"{site}-{sku}-{units}"
    with store.db:
        store.db.execute("INSERT OR IGNORE INTO drafts VALUES (?,?,?,?)",
                         (identifier, site, sku, units))
    return {"id": identifier}
