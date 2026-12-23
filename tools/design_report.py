#!/usr/bin/env python3
"""Summarize Impeccable JSON findings without treating review findings as scan errors."""
import json
import sys
from collections import Counter
from pathlib import Path

findings = json.loads(Path(sys.argv[1]).read_text())
if not isinstance(findings, list):
    raise ValueError("Expected an array of Impeccable findings")
print("## Impeccable design audit")
print()
print(f"**{len(findings)} findings** across {len({item['file'] for item in findings})} files with findings.")
print()
for severity, count in sorted(Counter(item["severity"] for item in findings).items()):
    print(f"- {severity}: {count}")
print()
print("| Rule | Findings |")
print("| --- | ---: |")
for rule, count in Counter(item["antipattern"] for item in findings).most_common():
    print(f"| {rule} | {count} |")
print()
print("Review-only static HTML/CSS scan. Repeated templates can produce repeated findings.")
print("A completed scan does not demonstrate full accessibility or visual correctness.")
