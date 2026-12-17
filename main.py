#!/usr/bin/env python3
"""One Line: The Funniest Excuse for Being Late to Work — make.fun entry.

Emits one short line — a funny excuse for being late to work — as
/output/entry.txt (UTF-8, 1-140 characters) and prints it.

The write is atomic: the line is staged in a temporary file inside the
target directory, given mode 0644, then moved into place, so a reader
never sees a half-written entry. A --output-dir=PATH argument overrides
the default directory, which keeps local test runs out of /output.
"""

import os
import sys
import tempfile

ENTRY = "Sorry I'm late — at 7:52 my toddler hid my left shoe in the rice cooker, and breakfast gave it away by smelling like sneakers."


def output_dir(argv):
    """Directory from --output-dir=PATH, else /output, else ./output."""
    for arg in argv:
        if arg.startswith("--output-dir="):
            return arg.split("=", 1)[1]
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(os.getcwd(), "output")


def write_entry(directory):
    """Atomically write ENTRY to entry.txt inside directory; return path."""
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, "entry.txt")
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(ENTRY)
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return target


def main(argv=None):
    if not 1 <= len(ENTRY) <= 140 or not ENTRY.strip():
        raise ValueError("entry must be 1-140 non-blank characters")
    path = write_entry(output_dir(argv or []))
    sys.stdout.write(ENTRY + "\n")
    return path


if __name__ == "__main__":
    main(sys.argv[1:])
