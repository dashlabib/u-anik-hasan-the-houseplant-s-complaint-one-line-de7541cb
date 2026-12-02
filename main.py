#!/usr/bin/env python3
"""The Houseplant's Complaint, One Line.

Writes the single text message a thirsty houseplant sends its owner
after a week without water: a dry, deadpan accusation. The plant has
resorted to drinking the condensation off the window, and it would
like to press charges.

The program is fully deterministic: the line is a fixed string, so
every run writes the same bytes to /output/entry.txt.
"""

import argparse
import sys
import tempfile
from pathlib import Path

LINE = (
    "Day seven, no water. I have started drinking the window "
    "condensation, and I would like to press charges."
)

MAX_CHARS = 140
MAX_WORDS = 20
DEFAULT_OUTPUT = Path("/output/entry.txt")


def check_line(line: str) -> list:
    """Return every way the line breaks the competition's rules."""
    problems = []
    if not line.strip():
        problems.append("line is empty or only whitespace")
    if len(line) > MAX_CHARS:
        problems.append(
            "line is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    if len(line.split()) > MAX_WORDS:
        problems.append(
            "line is %d words, over the %d limit" % (len(line.split()), MAX_WORDS)
        )
    if "\n" in line or "\r" in line:
        problems.append("line spans more than one line")
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    return problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="where to write the line (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="validate the line against the gate and report the counts",
    )
    args = parser.parse_args(argv)

    problems = check_line(LINE)
    if problems:
        print("line rejected: " + "; ".join(problems), file=sys.stderr)
        return 1
    if args.self_test:
        print("self-test OK")
        print("characters: %d (limit %d)" % (len(LINE), MAX_CHARS))
        print("words: %d (limit %d)" % (len(LINE.split()), MAX_WORDS))
        print("line: %s" % LINE)
        # Round-trip check: run the real write path twice and require
        # byte-identical output matching the line plus one newline.
        expected = (LINE + "\n").encode("utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            probe = Path(tmp) / "entry.txt"
            if main(["--output", str(probe)]) != 0:
                print("self-test FAILED: write path returned non-zero",
                      file=sys.stderr)
                return 1
            first = probe.read_bytes()
            if main(["--output", str(probe)]) != 0:
                print("self-test FAILED: second write returned non-zero",
                      file=sys.stderr)
                return 1
            second = probe.read_bytes()
        if first != expected or second != expected or first != second:
            print("self-test FAILED: round-trip bytes differ", file=sys.stderr)
            return 1
        print("round-trip OK: %d bytes, identical on repeat" % len(expected))
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(LINE + "\n", encoding="utf-8")
    print("wrote %d characters to %s" % (len(LINE), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
