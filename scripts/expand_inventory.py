"""Combine a saved OpenRouter catalogue with the web inventory. No inference calls."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for name in ("catalog", "web_inventory", "output"):
    parser.add_argument(name, type=Path)
args = parser.parse_args()
models = json.loads(args.catalog.read_text())["data"]
ids = set()
for model in models:
    architecture = model.get("architecture") or {}
    if "text" in architecture.get("input_modalities", []) and "text" in architecture.get("output_modalities", []):
        ids.add(model["id"])
if not ids:
    parser.error("No text-capable model IDs found")
inventory = json.loads(args.web_inventory.read_text())
inventory["OpenRouter"] = [f"API · {model_id} · retrieval unverified" for model_id in sorted(ids)]
with args.output.open("x") as out:
    json.dump(inventory, out, ensure_ascii=False, indent=2)
    out.write("\n")
print(f"{len(ids)} distinct text-capable API IDs")
