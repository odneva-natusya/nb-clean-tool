#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

notebook="${tmpdir}/sample.ipynb"
python3 - "$notebook" <<'PY'
import json
import sys
from pathlib import Path

data = {
    'cells': [
        {
            'cell_type': 'code',
            'execution_count': 4,
            'metadata': {},
            'outputs': [{'name': 'stdout', 'output_type': 'stream', 'text': ['hello']}],
            'source': ["print('hello')"],
        },
        {
            'cell_type': 'markdown',
            'metadata': {},
            'source': ['# Notes'],
        },
    ],
    'metadata': {},
    'nbformat': 4,
    'nbformat_minor': 5,
}
Path(sys.argv[1]).write_text(json.dumps(data, indent=1), encoding='utf-8')
PY

"${repo_root}/bin/nb-clean" --dry-run "$notebook" >"${tmpdir}/dry.out"
grep -q 'would strip' "${tmpdir}/dry.out"
python3 - "$notebook" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
assert data['cells'][0]['outputs'], 'dry run should not modify the notebook'
PY

"${repo_root}/bin/nb-clean" "$notebook" >"${tmpdir}/clean.out"
grep -q 'stripped' "${tmpdir}/clean.out"
python3 - "$notebook" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
cell = data['cells'][0]
assert cell['outputs'] == []
assert cell['execution_count'] is None
assert data['cells'][1]['cell_type'] == 'markdown'
PY

echo 'ok'
