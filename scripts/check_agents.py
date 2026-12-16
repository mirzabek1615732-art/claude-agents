#!/usr/bin/env python3
"""Validate every .claude/agents/*.md file (stdlib only)."""
import sys
from pathlib import Path

VALID_MODELS = {"haiku", "sonnet", "opus", "inherit"}
REQUIRED = ("name", "description", "model")


def check(path):
    problems = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError) as e:
        return [f"cannot read file: {e}"]
    if not lines or lines[0].strip() != "---":
        return ["file does not start with '---'"]
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return ["missing closing '---' for frontmatter"]
    fields = {}
    for line in lines[1:end]:
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            value = value.strip()
            if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
                value = value[1:-1]
            fields[key.strip()] = value
    for key in REQUIRED:
        if not fields.get(key):
            problems.append(f"missing or empty field '{key}'")
    if fields.get("name") and fields["name"] != path.stem:
        problems.append(f"name '{fields['name']}' does not match filename '{path.stem}'")
    if fields.get("model") and fields["model"] not in VALID_MODELS:
        problems.append(
            f"invalid model '{fields['model']}' (expected one of: {', '.join(sorted(VALID_MODELS))})"
        )
    if not "\n".join(lines[end + 1:]).strip():
        problems.append("body after frontmatter is empty")
    return problems


def main():
    root = Path(__file__).resolve().parent.parent
    files = sorted((root / ".claude" / "agents").glob("*.md"))
    if not files:
        print("No agent files found in .claude/agents/")
        return 1
    failed = False
    for f in files:
        problems = check(f)
        if problems:
            failed = True
            print(f"FAIL {f.name}: " + "; ".join(problems))
        else:
            print(f"OK  {f.name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
