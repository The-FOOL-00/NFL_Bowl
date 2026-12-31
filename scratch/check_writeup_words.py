# Let's inspect writeup and test trimming to ~1,900 words
import re

content = open("writeup/submission_writeup.md", encoding="utf-8").read()
words = len(content.split())
print(f"Current word count: {words}")
