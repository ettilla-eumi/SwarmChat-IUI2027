"""Small I/O helpers shared by the IUI reproduction scripts (Python 3.10+)."""
import ast
import csv
import hashlib
import json
import os
import sys
import types
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE_HASH = {'offline_v22.py': '5a0810cbcf9c3175f814da440c32708f543f7d6459e45a24ac6ca7b631cd4544', 'offline_final_ablation.py': '62599aa2b78e83e264c41ad13ae875af146bbd6f45c1adf7804a8c22b5ac7f37'}
ARCHIVE_HASH = {'gazebo_august.tar.gz': '40fd6111a021f3df8a19eef8cb6326fe8b1188cd8ba4fbb5467f8981ceb11d29'}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')

def save_csv(path, rows):
    rows = list(rows)
    if not rows:
        raise ValueError(f'No rows for {path.name}')
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load_engine(filename, root):
    path = BASE / 'source' / filename
    source = path.read_bytes()
    require(digest(source) == SOURCE_HASH[filename], f'Unrecognised source: {filename}')
    os.environ.update(SWARMCHAT_ROBOT_COUNT='10', SWARMCHAT_EXPERIMENT_SEED='101',
                      SWARMCHAT_MODE='technical_validation', SWARMCHAT_ENABLE_PARTICIPANT_MODE='0')
    module = types.ModuleType('iui_' + path.stem)
    sys.modules[module.__name__] = module
    exec(compile(source, str(path), 'exec'), module.__dict__)
    return module, module.EvaluationEngine(root)
