#!/usr/bin/env python3
"""ETH Tomorrow v3 — make.fun entry generator.

Writes the chosen Dec 10 price call to <output-dir>/entry.txt and
validates the competition gate (1-240 chars, 1-2 sentences) first.
Stdlib only, fully deterministic.
"""

import argparse
import os
import re
import sys

CURRENT_PRICE = 1508.0
TARGET_PRICE = 1562.4
INVALIDATION_PRICE = 1478.5

CALL = (
    "ETH extends Dec 9's +5% move to ${target:,.1f} by Dec 10 close, "
    "with shorts covering after the heavy-volume break above $1,467, "
    "invalidated at ${invalidation:,.1f}."
).format(target=TARGET_PRICE, invalidation=INVALIDATION_PRICE)

MIN_CHARS = 1
MAX_CHARS = 240


def count_sentences(text):
    """Count sentences: terminal punctuation followed by end of string
    or by a space and a capital letter (decimal points in prices like
    $1,562.4 must not count as sentence ends)."""
    stripped = text.strip()
    if not stripped:
        return 0
    ends = len(re.findall(r"[.!?](?=\s+[A-Z]|$)", stripped))
    return max(ends, 1)


def validate(text):
    # Internal consistency for a long call: target above current price,
    # invalidation below current price, and exactly one invalidation level.
    if not (TARGET_PRICE > CURRENT_PRICE > INVALIDATION_PRICE):
        raise ValueError(
            "inconsistent levels: target %.1f / current %.1f / "
            "invalidation %.1f" % (TARGET_PRICE, CURRENT_PRICE, INVALIDATION_PRICE)
        )
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            "entry length %d outside gate %d-%d chars"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    sentences = count_sentences(text)
    if not (1 <= sentences <= 2):
        raise ValueError("entry has %d sentences, gate is 1-2" % sentences)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write ETH Tomorrow v3 entry.")
    parser.add_argument(
        "--output-dir",
        default=os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
        help="Directory to write entry.txt into",
    )
    args = parser.parse_args(argv)

    validate(CALL)

    os.makedirs(args.output_dir, exist_ok=True)
    path = os.path.join(args.output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(CALL)
    print("wrote %s (%d chars, %d sentence)" % (path, len(CALL), count_sentences(CALL)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
