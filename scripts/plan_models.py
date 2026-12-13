"""Freeze a model inventory into a new project config without changing a previous run."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
for field in ('project', 'inventory', 'output'):
    parser.add_argument(field, type=Path)
parser.add_argument('--version', required=True)
args = parser.parse_args()
config = json.loads(args.project.read_text())
inventory = json.loads(args.inventory.read_text())
targets = []
for provider, modes in inventory.items():
    if not provider.strip() or not isinstance(modes, list) or not modes:
        parser.error('Each provider needs a list of model and interface labels')
    for mode in modes:
        if not isinstance(mode, str) or not mode.strip():
            parser.error('Empty or invalid model label')
        targets.append(f'{provider} / {mode}')
if not targets or len(set(targets)) != len(targets):
    parser.error('Empty inventory or duplicate targets')
config.update(platforms=targets, version=args.version)
with args.output.open('x') as out:
    json.dump(config, out, ensure_ascii=False, indent=2)
    out.write('\n')
