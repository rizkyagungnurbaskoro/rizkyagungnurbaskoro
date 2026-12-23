#!/usr/bin/env python3
"""Adds the people who left a rose to data/garden.json. Reads `gh issue list --json number,author` on stdin
and prints the numbers of the accepted issues, so that only those are thanked and closed.

Only the account name is used, never the text of an issue, and it must look like a GitHub login."""
import json
import re
import sys
from pathlib import Path

path = Path(__file__).resolve().parent.parent / "data/garden.json"
guests = json.loads(path.read_text())
for issue in sorted(json.load(sys.stdin), key=lambda i: i["number"]):
    login = (issue.get("author") or {}).get("login") or ""   # deleted accounts have none
    if len(login) > 39 or not re.fullmatch(r"[A-Za-z0-9]+(-[A-Za-z0-9]+)*", login):
        continue
    if login not in guests:
        guests.append(login)
    print(int(issue["number"]))
path.write_text(json.dumps(guests[-500:]) + "\n")
