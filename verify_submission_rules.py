import re
from pathlib import Path

text = Path("writeup/submission_writeup.md").read_text(encoding="utf-8")

# Word count
words = text.split()
word_count = len(words)

# Count figures and tables
figures = len(re.findall(r"FIGURE \d+:", text))
tables = len(re.findall(r"### Table \d+:", text))

print("=== SUBMISSION RULES COMPLIANCE AUDIT ===")
print(f"Total Words: {word_count} (Limit: 2,000 words)")
if word_count <= 2000:
    print("  [PASS] Word count strictly meets the <= 2,000 competition rule!")
else:
    print(f"  [FAIL] Word count exceeds 2,000 words by {word_count - 2000}!")

print(f"\nFigures Count: {figures}")
print(f"Tables Count:  {tables}")
print(f"Total Figures + Tables: {figures + tables} (Limit: < 10)")
if figures + tables < 10:
    print("  [PASS] Total figures and tables strictly under 10!")
else:
    print(f"  [FAIL] Too many figures and tables ({figures + tables})!")

# Check for ungrounded claims
red_flags = ["lateral physical force", "washed wide on 3rd & 10", "r = +0.23", "proven biological divergence"]
print("\nScanning for ungrounded narrative claims:")
for flag in red_flags:
    if flag.lower() in text.lower():
        print(f"  [WARNING] Found red-flag phrase: '{flag}'")
    else:
        print(f"  [PASS] No occurrence of '{flag}'")
