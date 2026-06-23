# ⚜️ Trishula-Boogie
> **Sovereign JSON Compactor & Cache-Aligner**

A lightweight, zero-dependency, pure-Python JSON data compactor built entirely within the Python standard library. It parses, slices, and formats JSON data dynamically, removing unnecessary keys and formatting outputs to maximize LLM prompt caching hit rates.

---

## █ Features
* **Zero Dependencies**: Pure standard library (`json`, `sys`, `argparse`, `pathlib`). No external proxy servers or Node.js daemons required.
* **Semantic Slicing**: Slices complex nested structures using dot-notation wildcards (e.g. `mlb.players.*.name`), keeping only the specific details requested and throwing away megabytes of context.
* **Deterministic Cache Alignment**: Recursively sorts all dictionary keys and removes whitespaces (`separators=(',', ':')`) so that structurally equivalent objects serialize to identical strings, optimizing LLM prompt cache hits.
* **Value Precision Truncation**: Rounds floats recursively to target decimal precisions to save token space.

---

## █ Usage Reference

### Compact and Slice JSON File
Keep only player names and runs statistics, rounding floats to 2 decimal places:
```bash
python trishula_boogie.py data.json --paths mlb.players.*.name mlb.players.*.stats.runs --output boogied.json
```

### Deterministic Output to Stdin/Stdout
```bash
cat data.json | python trishula_boogie.py - --paths status --precision 3
```

---

## █ Proof of Work (Verified Console Output)
```
> python test_trishula_boogie.py
...
----------------------------------------------------------------------
Ran 3 tests in 0.001s

OK
```

---

## █ CI/CD Integration
This repository is configured with a GitHub Actions workflow (`.github/workflows/ci.yml`) validating JSON compaction and serialization against Python versions `3.10`, `3.11`, and `3.12` on every push to the `main` branch.
