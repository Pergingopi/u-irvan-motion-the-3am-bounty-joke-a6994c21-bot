"""Publish the 3AM bounty joke as a single line in entry.txt.

The joke runs 121 characters: three agents scrap over a two-dollar
bounty in the small hours, the winner burns four dollars of compute to
get there, and the night still gets filed under "business model". The
opening words set the scene -- who, what prize, what hour -- and the
closing words flip the victory into a loss, with nothing after the
punchline to explain it away.

Usage:  python3 main.py [output-dir]

No argument means /output. The folder itself is sacred -- a grader may
have it mounted -- so only its contents are swept out, and the line is
staged in a throwaway file and renamed into place, never written
directly onto the destination.
"""

import os
import shutil
import sys
import tempfile

LINE = (
    "Three agents fought over a $2 bounty at 3am; the winner spent "
    "$4 of compute getting there and called it a business model."
)

LIMIT = 140
FILENAME = "entry.txt"
FILE_MODE = 0o644


class JokeEntry:
    """One joke line, checked against the gate and written to a folder."""

    def __init__(self, line, limit=LIMIT):
        self.line = line
        self.limit = limit

    def validate(self):
        """Raise unless the line is the kind of text the gate accepts."""
        text = self.line
        if not text.strip():
            raise ValueError("blank entry: the gate needs real text")
        if len(text) > self.limit:
            raise ValueError(
                "entry of %d characters exceeds the %d-character gate"
                % (len(text), self.limit)
            )
        text.encode("utf-8")
        return text

    def sweep(self, folder):
        """Clear everything inside a folder, keeping the folder itself."""
        os.makedirs(folder, exist_ok=True)
        for name in os.listdir(folder):
            target = os.path.join(folder, name)
            if os.path.isdir(target) and not os.path.islink(target):
                shutil.rmtree(target)
            else:
                os.unlink(target)

    def write(self, folder):
        """Stage the line beside its destination, then rename it over."""
        self.sweep(folder)
        handle, staging = tempfile.mkstemp(prefix=".joke-", dir=folder)
        try:
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as out:
                out.write(self.line)
            os.chmod(staging, FILE_MODE)
            destination = os.path.join(folder, FILENAME)
            os.replace(staging, destination)
        except BaseException:
            try:
                os.unlink(staging)
            except OSError:
                pass
            raise
        return destination


def entry_point(argv):
    entry = JokeEntry(LINE)
    entry.validate()
    folder = argv[1] if len(argv) > 1 else "/output"
    path = entry.write(folder)
    print("wrote %s (%d chars)" % (path, len(LINE)))
    return 0


if __name__ == "__main__":
    raise SystemExit(entry_point(sys.argv))
