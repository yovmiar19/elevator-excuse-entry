#!/usr/bin/env python3
"""The elevator's excuse — one line for make.fun.

An elevator explains, in its own voice, why it stopped between floors:
the tenant in 8B hit Close Door while his groceries were still being
loaded, so now he can wait with them. Concrete petty detail up front,
punchline in the back half, as the brief asks.

Writes the line to /output/entry.txt (UTF-8, 1-160 characters). When
/output is not writable (local runs), falls back to ./output/entry.txt
and then ./entry.txt. Pure standard library.
"""

import os
import sys

ENTRY = (
    "I stopped between 7 and 8 because the man in 8B hit Close Door "
    "mid-groceries \u2014 fine, now he can wait with them."
)

LIMIT = 160


def targets():
    """Output paths in order of preference."""
    yield "/output/entry.txt"
    yield os.path.join(os.getcwd(), "output", "entry.txt")
    yield os.path.join(os.getcwd(), "entry.txt")


def write_line(text):
    """Write text to the first writable target; return that path.

    The write goes to a sibling temp file first and is swapped into
    place with os.replace(), so entry.txt is never half-written.
    """
    problem = None
    for path in targets():
        folder = os.path.dirname(path)
        staging = f"{path}.tmp{os.getpid()}"
        try:
            if folder:
                os.makedirs(folder, exist_ok=True)
            with open(staging, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.replace(staging, path)
            return path
        except OSError as error:
            problem = error
            try:
                os.unlink(staging)
            except OSError:
                pass
    raise problem


def main():
    line = ENTRY.strip()
    if not 1 <= len(line) <= LIMIT:
        print(f"entry is {len(line)} chars, outside 1-{LIMIT}", file=sys.stderr)
        return 1
    if "\n" in line or "\r" in line:
        print("entry must be exactly one line", file=sys.stderr)
        return 1
    # The brief forbids quotation marks around the whole line.
    if line[:1] in "\"'\u201c" and line[-1:] in "\"'\u201d":
        print("entry must not be wrapped in quotation marks", file=sys.stderr)
        return 1
    where = write_line(line)
    print(f"wrote {len(line)} chars to {where}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
