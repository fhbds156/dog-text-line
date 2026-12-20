#!/usr/bin/env python3
"""Write the dog's text message to entry.txt.

The joke is a deadpan hostage note typed by a dog: it opens with a
complaint every dog owner recognises (the vacuum as a dignity-eating
monster), then escalates to a buried left shoe held hostage until
dinner moves earlier, and closes with the ransom terms a dog would
actually set: cheese, and no cops. The lowercase, stop-start texting
voice keeps it believable as a dog with a phone, and each short
sentence adds a new beat instead of padding one gag.

Selection notes (candidate elimination summary):
- Pure squirrel-alert texts were cut: the squirrel premise is the
  first thing every entrant writes and reads as a caption, not a text.
- Guilt-confession lines about chewed shoes were cut on their own:
  familiar territory, and the payoff is a soft apology with no twist.
- "You left without me" abandonment lines were cut: sweet, but the
  laugh is thin and the voice drifts toward a generic pet meme.
- The chosen line keeps the shoe but flips guilt into leverage: the
  dog is not sorry, it is negotiating, and the ransom demand lands
  the final punch in four words.
"""

import os
from pathlib import Path

# The selected line, exactly as it will be judged. It is split across
# two literals only for source readability; the joined value is the
# single 129-character text checked against the gate below.
LINE = (
    "human. the vacuum ate my dignity again. also, your left shoe "
    "is buried hostage until dinner moves earlier. bring cheese, no cops."
)

# Make sure the default output directory exists even before main()
# runs, so a bare import in the harness cannot fail on a missing
# /output. Locally /output may not be writable, so never let this
# guard raise: main() creates the real target directory itself.
try:
    os.makedirs("/output", exist_ok=True)
except OSError:
    pass


def check_gate(line: str) -> None:
    """Refuse to emit anything the sealed scorer would reject.

    Gate: UTF-8 text, 1 to 160 characters, not only whitespace. The
    trailing newline appended on write is not counted as part of
    the line. The brief also asks for a single line, so embedded
    newlines are rejected here too.
    """
    if not 1 <= len(line) <= 160:
        raise ValueError(f"entry is {len(line)} characters, gate is 1-160")
    if "\n" in line or "\r" in line or not line.strip():
        raise ValueError("entry must be one non-blank line")
    if line != line.strip():
        # Leading or trailing spaces would waste gate characters and
        # could be trimmed differently by the scorer; reject them so
        # the scored text is exactly the text validated here.
        raise ValueError("entry must not have leading or trailing space")
    line.encode("utf-8")  # raises if the text is not encodable


def main() -> int:
    """Validate the line, write entry.txt, and verify it by read-back."""
    check_gate(LINE)
    payload = (LINE + "\n").encode("utf-8")

    # The harness points MAKEFUN_OUTPUT_DIR at its output folder; fall
    # back to /output when run outside the harness. Only create the
    # directory if needed: never chmod it, since it may be owned by
    # the harness and changing its permissions could break collection.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)

    entry = output_dir / "entry.txt"
    entry.write_bytes(payload)

    # Best-effort readable permissions on the file itself. Some output
    # filesystems reject chmod, and that must not fail an otherwise
    # correct entry, so swallow OSError here.
    try:
        entry.chmod(0o644)
    except OSError:
        pass

    # Read the file back and compare bytes, so a truncated or altered
    # write is caught here rather than silently scored as a bad entry.
    if entry.read_bytes() != payload:
        raise OSError("entry.txt read-back does not match the line")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
