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
fields = keys + ["status", "observed_at", "settings", "answer_record", "cited_urls", "brand_mentioned", "target_fact_correct", "notes", "claim_linked_to_target"]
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
    def target(url):
        parsed = urlsplit(url)
        return (parsed.hostname, parsed.path.rstrip("/"))
    targets = {target(url) for url in cfg["target_urls"]}
    seen = set()
    counts = defaultdict(lambda: [0] * 5)
    with args.sheet.open(newline="") as src:
        for row in csv.DictReader(src):
            key = tuple(row[k] for k in keys)
            if key not in expected or key in seen:
                parser.error("Unexpected or repeated observation: " + str(key))
            seen.add(key)
            score = counts[(row["phase"], row["platform"], row["arm"])]
            score[0] += 1
            if row["status"] in {"pending", "blocked"}:
                continue
            if row["status"] != "ok" or not all(row[k].strip() for k in ["observed_at","settings","answer_record"]):
                parser.error("Completed rows need time, settings and answer evidence")
            if row["brand_mentioned"] not in {"0","1"} or row["target_fact_correct"] not in {"0","1","unknown"}:
                parser.error("Check manual labels")
            urls = row["cited_urls"].split()
            if any(urlsplit(u).scheme not in {"https","http"} or not urlsplit(u).hostname for u in urls):
                parser.error("Use absolute citation URLs separated by spaces")
            cited = any(target(u) in targets for u in urls)
            score[1] += 1
            score[2] += int(row["brand_mentioned"])
            score[3] += cited
            score[4] += cited and row["target_fact_correct"] == "1"
    if seen != expected:
        parser.error("Missing planned rows. Keep blocked/pending observations in the sheet.")
    print("phase platform arm | completed/planned | mentions | exact-page citations | accurate citations (counts)")
    for group, (planned, done, mentions, citations, accurate) in sorted(counts.items()):
        print(*group, "|", f"{done}/{planned}", "|", *( [mentions,citations,accurate] if done else ["NA"]*3))
