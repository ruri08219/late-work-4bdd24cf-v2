#!/usr/bin/env python3
"""Late-work excuse entry for the make.fun one-line bounty.

Running this file drops the excuse into entry.txt inside the chosen
output folder and echoes it to stdout. The folder defaults to /output
when that mount exists, otherwise ./output under the working directory,
and --output-dir=PATH points it anywhere else for local rehearsals.

The file lands atomically: bytes go to a scratch sibling first, the
scratch file is chmodded 0644, and os.replace swaps it over the final
name, so a grader polling the folder can never catch a partial write.
"""

import os
import sys
import tempfile

EXCUSE = (
    "Sorry I'm late — at 7:52 my toddler hid my left shoe in the "
    "rice cooker, and breakfast gave it away by smelling like sneakers."
)
MIN_CHARS = 1
MAX_CHARS = 140


def pick_folder(arguments):
    """Resolve where entry.txt belongs for this invocation."""
    for token in arguments:
        if token.startswith("--output-dir="):
            return token.partition("=")[2]
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(os.getcwd(), "output")


def check_excuse(text):
    """Refuse to ship anything outside the 1-140 character gate."""
    if len(text) < MIN_CHARS or len(text) > MAX_CHARS:
        raise ValueError("excuse length outside the allowed window")
    if not text.strip():
        raise ValueError("excuse must not be blank")


def place_entry(folder, text):
    """Stage text beside its destination, then swap it into place."""
    os.makedirs(folder, exist_ok=True)
    destination = os.path.join(folder, "entry.txt")
    descriptor, scratch = tempfile.mkstemp(
        dir=folder, prefix=".scratch-", suffix=".part"
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.chmod(scratch, 0o644)
        os.replace(scratch, destination)
    except BaseException:
        if os.path.exists(scratch):
            os.unlink(scratch)
        raise
    return destination


def run(arguments=None):
    """Validate the excuse, write it out, and print it."""
    check_excuse(EXCUSE)
    written = place_entry(pick_folder(arguments or []), EXCUSE)
    sys.stdout.write(EXCUSE + "\n")
    return written


if __name__ == "__main__":
    run(sys.argv[1:])
