#!/usr/bin/env python3
"""Dry-run checks for the /now issue-form parser."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from now_entry import build_block, insert_block, parse_issue_form

SAMPLE_BODY = """### Month & place

February 2027 · Nairobi

### Work

Security engineering: incident triage, malware analysis and hardening products.

### Building

_No response_

### Learning

Reading the Apalis changelog.

### Reading

_No response_

### Contributing

_No response_

### Speaking

Workshop notes.

### Other notes

_No response_
"""

EXPECTED_BLOCK = """## February 2027 · Nairobi

- **Work:** Security engineering: incident triage, malware analysis and hardening products.
- **Learning:** Reading the Apalis changelog.
- **Speaking:** Workshop notes.
"""

EXISTING = """# Now

Newest entry goes at the top. Each entry starts with a `##` date heading, then notes.

## January 2027 · Nairobi

- **Work:** Security engineering: incident triage, malware analysis and hardening products.
"""


class NowEntryParserTest(unittest.TestCase):
    def test_sample_issue_body_becomes_expected_block(self):
        fields = parse_issue_form(SAMPLE_BODY)
        self.assertEqual(fields["building"], "")
        self.assertEqual(fields["reading"], "")
        self.assertEqual(build_block(fields), EXPECTED_BLOCK)

    def test_new_block_is_inserted_above_the_previous_entry(self):
        updated = insert_block(EXISTING, EXPECTED_BLOCK)
        self.assertLess(updated.index("## February 2027"), updated.index("## January 2027"))
        self.assertIn("Workshop notes.\n\n## January 2027", updated)
        self.assertIn("Newest entry goes at the top.", updated)
        self.assertTrue(updated.startswith("# Now\n"))

    def test_heading_injection_in_month_place_is_flattened(self):
        fields = parse_issue_form("### Month & place\n\nMarch 2027 · Nairobi\n## injected\n")
        block = build_block(fields)
        self.assertTrue(block.startswith("## March 2027 · Nairobi ## injected\n"))
        self.assertEqual(block.count("\n## "), 0)


if __name__ == "__main__":
    unittest.main()
