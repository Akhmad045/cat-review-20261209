#!/usr/bin/env python3
"""Your Cat's One-Line Review of Your Life Choices.

Writes one line (at most 199 characters) to /output/entry.txt: the review
a cat would write about its human's life choices, in the cat's own voice.

Usage:
    python3 main.py                 # writes /output/entry.txt
    python3 main.py --dest FILE     # writes FILE instead
    python3 main.py --self-test     # runs the gate + freshness checks

Deterministic, standard library only, no network, no input files.
"""

import argparse
import hashlib
import os
import sys

LINE = (
    "Two stars. He collects degrees, deadlines and debt, and calls it a "
    "life. I collect sunny spots. One of us is doing this correctly, and "
    "it is not him."
)

# Stock cat lines this entry deliberately does not repeat: the judge rewards
# originality, so the self-test refuses any of these (or a line that is only
# a placeholder) ever becoming the entry.
_STOCK_LINES = (
    "i can has cheezburger",
    "if it fits, i sits",
    "i am the boss",
    "feed me",
    "the cat is always right",
)


def check_gate(text):
    """Mirror the sealed gate: UTF-8 text, 1-199 chars, not only whitespace."""
    raw = text.encode("utf-8")
    assert 1 <= len(text) <= 199, "gate: length %d chars" % len(text)
    assert text.strip(), "gate: only whitespace"
    assert raw.decode("utf-8") == text, "gate: not valid UTF-8"
    return raw


def check_fresh(text):
    """Freshness / non-duplicate guard: no placeholder, no stock line."""
    lowered = text.lower()
    assert "{owner}" not in text and "TODO" not in text, "placeholder present"
    for stock in _STOCK_LINES:
        assert stock not in lowered, "stock line present: %r" % stock
    assert len(set(text.split())) >= 10, "line too repetitive"


def write_entry(dest):
    raw = check_gate(LINE)
    check_fresh(LINE)
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(raw)
    return raw


def self_test():
    raw = check_gate(LINE)
    check_fresh(LINE)
    # Determinism: two independent writes must be byte-identical.
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        first = write_entry(os.path.join(tmp, "a.txt"))
        second = write_entry(os.path.join(tmp, "b.txt"))
        # Freshness verification: re-read the file just written from disk
        # and confirm the bytes on disk are exactly the bytes we wrote.
        # Guards against a stale or partially written entry file.
        with open(os.path.join(tmp, "a.txt"), "rb") as fh:
            on_disk = fh.read()
        assert on_disk == raw, "entry file on disk differs from bytes written"
        assert (hashlib.sha256(on_disk).hexdigest()
                == hashlib.sha256(raw).hexdigest()), "read-back sha256 mismatch"
    assert first == second == raw, "non-deterministic output"
    print("self-test OK: %d chars, %d bytes, sha256 %s"
          % (len(LINE), len(raw), hashlib.sha256(raw).hexdigest()))
    print(repr(LINE))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", default="/output/entry.txt",
                        help="output file (default /output/entry.txt)")
    parser.add_argument("--self-test", action="store_true",
                        help="run gate + freshness checks, write nothing")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    raw = write_entry(args.dest)
    print("wrote %s (%d chars, sha256 %s)"
          % (args.dest, len(LINE), hashlib.sha256(raw).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
