#!/usr/bin/env python3
"""
test_trishula_boogie.py
Unit tests for Trishula-Boogie JSON compactor.
"""

import unittest
from trishula_boogie import slice_json_wildcard, compress_values, deterministic_serialize

class TestBoogie(unittest.TestCase):
    def test_json_slicing(self):
        data = {
            "mlb": {
                "league": "American",
                "players": [
                    {"name": "Ovechkin", "age": 40, "stats": {"runs": 4, "hits": 10}},
                    {"name": "Caufield", "age": 25, "stats": {"runs": 1, "hits": 5}}
                ]
            }
        }
        
        # Slice only player names and their runs stat
        paths = ["mlb.players.*.name", "mlb.players.*.stats.runs"]
        sliced = slice_json_wildcard(data, paths)
        
        expected = {
            "mlb": {
                "players": [
                    {"name": "Ovechkin", "stats": {"runs": 4}},
                    {"name": "Caufield", "stats": {"runs": 1}}
                ]
            }
        }
        self.assertEqual(sliced, expected)

    def test_compress_values(self):
        data = {
            "rate": 45.1234567,
            "list": [1.98765, {"nested": 0.000123}]
        }
        compressed = compress_values(data, precision=3)
        expected = {
            "rate": 45.123,
            "list": [1.988, {"nested": 0.0}]
        }
        self.assertEqual(compressed, expected)

    def test_deterministic_serialization(self):
        # Unsorted dict keys
        data = {"z": 1, "a": 2, "m": {"c": 3, "a": 4}}
        serialized = deterministic_serialize(data)
        # Should be sorted: {"a":2,"m":{"a":4,"c":3},"z":1} with no spaces
        self.assertEqual(serialized, '{"a":2,"m":{"a":4,"c":3},"z":1}')

if __name__ == "__main__":
    unittest.main()
