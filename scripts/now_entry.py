#!/usr/bin/env python3
"""Turn a GitHub issue-form body into a now.md entry.

Issue text is untrusted. Callers pass it through the environment or files,
never by interpolating it into a shell command.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

FIELDS = (
    ("Month & place", "month_place"),
    ("Work", "work"),
    ("Building", "building"),
    ("Learning", "learning"),
    ("Reading", "reading"),
    ("Contributing", "contributing"),
    ("Speaking", "speaking"),
    ("Other notes", "other"),
)

BULLET_LABELS = {
    "work": "Work",
    "building": "Building",
    "learning": "Learning",
    "reading": "Reading",
    "contributing": "Contributing",
    "speaking": "Speaking",
    "other": "Notes",
}

OWNER_LOGIN = "DarynOngera"
OWNER_ASSOCIATION = "OWNER"
NO_RESPONSE = "_No response_"


def parse_issue_form(body: str) -> dict[str, str]:
    """Parse the markdown GitHub writes for an issue form."""
    sections: dict[str, list[str]] = {}
    current = None
    for raw_line in (body or "").splitlines():
        heading = re.match(r"^###\s+(.+?)\s*$", raw_line)
        if heading:
            current = heading.group(1).strip()
            sections.setdefault(current, [])
            continue
        if current is not None:
            sections[current].append(raw_line)

    parsed: dict[str, str] = {}
    for label, key in FIELDS:
        lines = sections.get(label, [])
        text = "\n".join(lines).strip()
        if not text or text == NO_RESPONSE:
            parsed[key] = ""
        else:
            parsed[key] = text
    return parsed


def one_line(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def build_block(fields: dict[str, str]) -> str:
    month_place = one_line(fields.get("month_place", ""))
    if not month_place:
        raise ValueError("Month & place is required")

    bullets = []
    for key, label in BULLET_LABELS.items():
        text = (fields.get(key) or "").strip()
        if not text or text == NO_RESPONSE:
            continue
        # Keep markdown, but stop a field from opening a new notebook entry.
        safe_lines = []
        for line in text.splitlines():
            if re.match(r"^##\s+", line):
                line = "\\" + line
            safe_lines.append(line)
        bullets.append(f"- **{label}:** " + "\n  ".join(safe_lines))

    block = f"## {month_place}\n"
    if bullets:
        block += "\n" + "\n".join(bullets) + "\n"
    else:
        block += "\n"
    return block


def insert_block(now_md: str, block: str) -> str:
    """Insert a new entry above the current first dated entry."""
    lines = now_md.splitlines(keepends=True)
    insert_at = None
    for index, line in enumerate(lines):
        if line.startswith("## "):
            insert_at = index
            break
    if insert_at is None:
        prefix = now_md if now_md.endswith("\n") or now_md == "" else now_md + "\n"
        if prefix and not prefix.endswith("\n"):
            prefix += "\n"
        return prefix + ("\n" if prefix else "") + block
    before = "".join(lines[:insert_at])
    after = "".join(lines[insert_at:])
    if before and not before.endswith("\n"):
        before += "\n"
    if before and not before.endswith("\n\n"):
        before += "\n"
    if not block.endswith("\n"):
        block += "\n"
    if after and not block.endswith("\n\n"):
        block += "\n"
    return before + block + after


def authorized(login: str, association: str) -> bool:
    return login == OWNER_LOGIN and association == OWNER_ASSOCIATION


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply a /now issue form to now.md")
    parser.add_argument("--now", default="now.md")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--body-file", help="Read the issue body from a file")
    args = parser.parse_args(argv)

    login = os.environ.get("ISSUE_USER", "")
    association = os.environ.get("ISSUE_ASSOCIATION", "")
    if not args.dry_run and not authorized(login, association):
        print("skip: issue author is not the repository owner")
        return 0

    if args.body_file:
        body = Path(args.body_file).read_text(encoding="utf-8")
    else:
        body = os.environ.get("ISSUE_BODY", "")

    fields = parse_issue_form(body)
    block = build_block(fields)
    now_path = Path(args.now)
    current = now_path.read_text(encoding="utf-8") if now_path.exists() else ""
    updated = insert_block(current, block)

    if args.dry_run:
        sys.stdout.write(block)
        return 0

    now_path.write_text(updated, encoding="utf-8")
    message_path = Path(os.environ.get("NOW_COMMIT_MESSAGE_FILE", "now-commit-message.txt"))
    message_path.write_text(f"now: {one_line(fields['month_place'])}\n", encoding="utf-8")
    print(f"updated {now_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
