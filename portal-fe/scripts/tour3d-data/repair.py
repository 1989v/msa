#!/usr/bin/env python3
"""Idempotently clean only invalid/zero-area exported polygon features."""
import json
from pathlib import Path
from geometry import clean_dataset

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2] / 'public/dioramas/tours'
    sites = json.loads((root.parents[2] / 'src/pages/place/tour3d/sites.json').read_text())
    assert len(sites) == 105, 'Review the scene catalogue before expanding repair scope'
    for path in sorted(root / f"{site['id']}.json" for site in sites):
        data = json.loads(path.read_text())
        before = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
        clean_dataset(data)
        after = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
        if before != after:
            path.write_text(after)
            print(path.stem)
