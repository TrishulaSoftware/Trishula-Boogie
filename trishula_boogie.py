#!/usr/bin/env python3
"""
trishula_boogie.py
Trishula Sovereign Tooling Suite — JSON Compactor & Cache-Aligner

Slices large JSON datasets using wildcard paths, rounds floats,
and deterministic-serializes the result to optimize LLM context size and prompt caching.
"""

import json
import argparse
import sys
from pathlib import Path

def extract_wildcard_paths(data, path_parts, current_path=""):
    if not path_parts:
        return {current_path: data}

    part = path_parts[0]
    next_parts = path_parts[1:]

    results = {}
    if part == "*":
        if isinstance(data, dict):
            for k, v in data.items():
                p = f"{current_path}.{k}" if current_path else k
                results.update(extract_wildcard_paths(v, next_parts, p))
        elif isinstance(data, list):
            for idx, item in enumerate(data):
                p = f"{current_path}.{idx}" if current_path else str(idx)
                results.update(extract_wildcard_paths(item, next_parts, p))
    else:
        if isinstance(data, dict) and part in data:
            p = f"{current_path}.{part}" if current_path else part
            results.update(extract_wildcard_paths(data[part], next_parts, p))
        elif isinstance(data, list):
            try:
                idx = int(part)
                if 0 <= idx < len(data):
                    p = f"{current_path}.{part}" if current_path else part
                    results.update(extract_wildcard_paths(data[idx], next_parts, p))
            except ValueError:
                pass
    return results

def set_by_path(target, path_str, value):
    parts = path_str.split('.')
    curr = target
    for i, part in enumerate(parts[:-1]):
        if isinstance(curr, dict):
            if part not in curr:
                next_part = parts[i+1]
                try:
                    int(next_part)
                    curr[part] = []
                except ValueError:
                    curr[part] = {}
            curr = curr[part]
        elif isinstance(curr, list):
            try:
                idx = int(part)
                while len(curr) <= idx:
                    curr.append(None)
                if curr[idx] is None:
                    next_part = parts[i+1]
                    try:
                        int(next_part)
                        curr[idx] = []
                    except ValueError:
                        curr[idx] = {}
                curr = curr[idx]
            except ValueError:
                return
    
    last_part = parts[-1]
    if isinstance(curr, dict):
        curr[last_part] = value
    elif isinstance(curr, list):
        try:
            idx = int(last_part)
            while len(curr) <= idx:
                curr.append(None)
            curr[idx] = value
        except ValueError:
            pass

def slice_json_wildcard(data, path_patterns):
    rebuilt = {}
    for pattern in path_patterns:
        parts = pattern.split('.')
        resolved = extract_wildcard_paths(data, parts)
        for path_str, val in resolved.items():
            set_by_path(rebuilt, path_str, val)
    return rebuilt

def compress_values(data, precision=2):
    if isinstance(data, dict):
        return {k: compress_values(v, precision) for k, v in data.items()}
    elif isinstance(data, list):
        return [compress_values(x, precision) for x in data]
    elif isinstance(data, float):
        return round(data, precision)
    return data

def deterministic_serialize(data) -> str:
    return json.dumps(data, sort_keys=True, separators=(',', ':'))

def main():
    parser = argparse.ArgumentParser(description="Trishula-Boogie JSON Compactor.")
    parser.add_argument("file", help="Path to input JSON file.")
    parser.add_argument("-p", "--paths", nargs="+", help="Dot-notation paths to keep (e.g. mlb.players.*.name).")
    parser.add_argument("-pr", "--precision", type=int, default=2, help="Float decimal precision.")
    parser.add_argument("-o", "--output", help="Output file path.")
    
    args = parser.parse_args()
    
    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
        
    try:
        data = json.loads(file_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Error parsing JSON: {e}")
        sys.exit(1)
        
    if args.paths:
        data = slice_json_wildcard(data, args.paths)
        
    data = compress_values(data, args.precision)
    
    serialized = deterministic_serialize(data)
    
    if args.output:
        try:
            Path(args.output).write_text(serialized, encoding="utf-8")
            print(f"[BOOGIED] Saved compacted JSON to: {args.output}")
        except Exception as e:
            print(f"Error writing output: {e}")
            sys.exit(1)
    else:
        print(serialized)

if __name__ == "__main__":
    main()
