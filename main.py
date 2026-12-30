#!/usr/bin/env python3
"""Write the bus's one-sentence excuse to /output/entry.txt.

The sentence is spoken by the bus itself, in first person, to the rider
it drove past while he stood waving at the shelter. Pure standard
library, no imports beyond os and sys.
"""

import os
import sys

# The entry: exactly one sentence, one terminal full stop, no
# abbreviations carrying extra periods.
EXCUSE = (
    "You have waved at me from that shelter for 214 mornings, Martin, "
    "without once boarding, so today I assumed we were just friends "
    "and waved back with my wipers."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Raise ValueError unless text is one clean sentence in range."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if text != text.strip():
        raise ValueError("entry must not have surrounding whitespace")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be %d-%d characters, got %d"
            % (MIN_CHARS, MAX_CHARS, len(text))
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.endswith("."):
        raise ValueError("entry must end with a full stop")
    if text.count(".") != 1:
        raise ValueError("entry must be exactly one sentence")
    for mark in ("!", "?"):
        if mark in text:
            raise ValueError("entry must be exactly one sentence")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    for char in text:
        if ord(char) < 32 or ord(char) == 127:
            raise ValueError("entry must not contain control characters")
    # The gate reads UTF-8 text; make sure the sentence encodes cleanly
    # and round-trips before anything is written.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry must round-trip as UTF-8")
    return text


def output_path():
    """Return where the entry goes; env override is for local tests."""
    override = os.environ.get("BUS_STOP_EXCUSE_OUTPUT")
    if override:
        return override
    return "/output/entry.txt"


def main():
    text = validate(EXCUSE)
    path = output_path()
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    # Write to a sibling temp file and rename, so a reader never sees
    # a half-written entry if the run is interrupted.
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp_path, path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
