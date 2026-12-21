#!/usr/bin/env python3
"""Text From Dad: write one short reply a dad sends back to his kid.

Design notes for the line itself, because dad would want a receipt:

* It opens with an inventory, not a greeting. Dad has walked the
  property, found three offences, and is reporting back.
* The middle escalates quietly: the left-behind things are not lost,
  they have been adopted. The jacket, in particular, fits.
* It ends the only way a dad text can end: a Sunday summons dressed
  up as a negotiation, signed "- Dad" because dad signs his texts
  like letters, just in case the phone number was not a clue.

The program validates the line (single line, 1-160 characters, plain
UTF-8) and writes it to /output/entry.txt for the grader. When run
locally without a writable /output, it falls back to ./output so the
entry can be tested before it is submitted. The output is fully
deterministic: same line, every run, no randomness, no network.
"""

import os
import sys

LINE = (
    "Gate open, porch light on, your good jacket left here. "
    "I've adopted all three. The jacket fits. "
    "Come Sunday and negotiate its release. - Dad"
)

MAX_CHARS = 160
MIN_CHARS = 1


def validate(line: str) -> str:
    """Return the cleaned line if it is a legal entry.

    A legal entry is one non-empty line of at most 160 characters.
    Anything else raises ValueError so a bad edit fails loudly here
    instead of quietly scoring zero in front of the judge.
    """
    cleaned = line.strip()
    if len(cleaned) < MIN_CHARS:
        raise ValueError("entry is empty")
    if "\n" in cleaned or "\r" in cleaned or "\t" in cleaned:
        raise ValueError("entry must be a single line of plain text")
    if len(cleaned) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(cleaned)} characters, over the {MAX_CHARS} limit"
        )
    # The line must survive a UTF-8 round trip unchanged.
    if cleaned.encode("utf-8").decode("utf-8") != cleaned:
        raise ValueError("entry is not clean UTF-8 text")
    return cleaned


def candidate_paths() -> list[str]:
    """Where the entry may be written, grader location first."""
    return [
        "/output/entry.txt",
        os.path.join(os.getcwd(), "output", "entry.txt"),
    ]


def write_entry(line: str) -> str:
    """Write the line to the first writable candidate path.

    The grader reads /output/entry.txt as another user, so the file
    is left mode 0644 and its folder mode 0755. Locally, /output may
    not exist or may not be writable; then ./output/entry.txt is
    used so the same code path can be exercised in testing.
    """
    last_error: OSError | None = None
    for path in candidate_paths():
        try:
            folder = os.path.dirname(path)
            os.makedirs(folder, exist_ok=True)
            os.chmod(folder, 0o755)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(line + "\n")
            os.chmod(path, 0o644)
            return path
        except OSError as err:  # try the next candidate
            last_error = err
    raise RuntimeError(f"could not write entry anywhere: {last_error}")


def main() -> int:
    line = validate(LINE)
    path = write_entry(line)
    # Read it back: what the judge sees is what is on disk, not what
    # we meant to write. A mismatch is a bug, not an entry.
    with open(path, encoding="utf-8") as fh:
        on_disk = fh.read().strip()
    if on_disk != line:
        print(f"error: wrote {line!r} but read back {on_disk!r}", file=sys.stderr)
        return 1
    print(line)
    print(f"({len(line)} characters, written to {path})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
