# nb-clean-tool

Notebook files collect large output blobs and stale execution counts when they are committed. This repository provides a small shell entry point plus a Python helper that clears those fields in place while leaving markdown, metadata, and cell sources untouched.

## What it does

- Walks one or more `.ipynb` files or directories recursively.
- Clears `outputs` for every code cell.
- Resets `execution_count` to `null`.
- Keeps notebook metadata, markdown cells, and source text as-is.
- Prints a summary and exits non-zero when a file cannot be parsed.
- Supports a dry run that reports changes without writing.

## Usage

```bash
bin/nb-clean --dry-run notebooks/
bin/nb-clean notebooks/ reports/archive.ipynb
```

A typical run prints one line per changed notebook:

```text
stripped notebooks/demo.ipynb
1 notebook(s) cleaned
```

Dry runs use the same walk and print `would strip` instead.

## Edge cases

- Directories are searched for files ending in `.ipynb`.
- Missing paths stop the run with exit code `1`.
- Malformed JSON is reported per file; other files are still processed.
- Files with no code outputs are left byte-for-byte unchanged.
- The helper writes through a temporary file before replacing the notebook.

## Tests

```bash
bash tests/test_nb_clean.sh
```

The test script builds a temporary notebook, checks that dry runs leave outputs intact, then verifies the in-place cleanup result.

## Limits

This is a focused cleanup tool, not a notebook linter. It does not validate notebook schema versions or rewrite cell IDs. Python 3 is required at runtime; the shell wrapper itself has no package dependencies.
