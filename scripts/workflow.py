"""Generate a measurement sheet or summarize reviewed observations. Python 3."""
import argparse
import csv
import itertools
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("action", choices=["init", "score"])
parser.add_argument("project", type=Path)
parser.add_argument("sheet", type=Path)
args = parser.parse_args()
cfg = json.loads(args.project.read_text())
keys = ["project", "version", "phase", "arm", "intent", "prompt", "platform", "repeat"]
fields = keys + ["status", "observed_at", "settings", "answer_record", "cited_urls", "brand_mentioned", "target_fact_correct", "notes", "claim_linked_to_target", "brand_correct", "homepage_candidates"]
plan = []
for phase, item, platform, repeat in itertools.product(["before", "after"], cfg["questions"], cfg["platforms"], range(1, cfg["repeats"] + 1)):
    plan.append([cfg["project"], cfg["version"], phase, item["arm"], item["intent"], item["prompt"], platform, str(repeat)])
expected = {tuple(row) for row in plan}
if not plan or len(expected) != len(plan):
    parser.error("Empty or duplicate plan")
if args.action == "init":
    with args.sheet.open("x", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(fields)
        writer.writerows(row + ["pending"] + [""] * (len(fields) - len(keys) - 1) for row in plan)
else:
    from score_v2 import print_scores, audit
    with args.sheet.open(newline="") as stream:
        print_scores(audit(cfg, csv.DictReader(stream)))
