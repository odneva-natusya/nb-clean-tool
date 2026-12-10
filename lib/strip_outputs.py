#!/usr/bin/env python3
'''Remove saved outputs from Jupyter notebooks.'''

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Optional, Sequence


def strip_notebook(path: Path, dry_run: bool) -> bool:
    '''Clear code cell outputs and execution counts.'''
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except OSError as exc:
        raise ValueError(f'cannot read notebook: {exc}') from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f'invalid notebook JSON: {exc}') from exc

    if not isinstance(data, dict):
        raise ValueError('notebook root must be a JSON object')

    cells = data.get('cells')
    if not isinstance(cells, list):
        raise ValueError('notebook has no cells array')

    changed = False
    for cell in cells:
        if not isinstance(cell, dict) or cell.get('cell_type') != 'code':
            continue
        if cell.get('outputs') != []:
            cell['outputs'] = []
            changed = True
        if cell.get('execution_count') is not None:
            cell['execution_count'] = None
            changed = True

    if changed and not dry_run:
        _write_notebook(path, data)
    return changed


def _write_notebook(path: Path, data: dict[str, object]) -> None:
    '''Write a notebook atomically in the usual JSON layout.'''
    handle = tempfile.NamedTemporaryFile(
        mode='w',
        encoding='utf-8',
        dir=str(path.parent),
        prefix=f'.{path.name}.',
        delete=False,
    )
    temp_path = Path(handle.name)
    try:
        with handle:
            json.dump(data, handle, ensure_ascii=False, indent=1)
            handle.write(os.linesep)
        os.replace(temp_path, path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog='strip_outputs.py',
        description='Strip saved outputs from Jupyter notebooks.',
    )
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('notebooks', nargs='+', metavar='PATH')
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    changed = 0
    errors = 0
    action = 'would strip' if args.dry_run else 'stripped'

    for name in args.notebooks:
        path = Path(name)
        try:
            if strip_notebook(path, args.dry_run):
                changed += 1
                print(f'{action} {path}')
        except (OSError, ValueError) as exc:
            errors += 1
            print(f'{path}: {exc}', file=sys.stderr)

    summary = 'need cleanup' if args.dry_run else 'cleaned'
    print(f'{changed} notebook(s) {summary}')
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
