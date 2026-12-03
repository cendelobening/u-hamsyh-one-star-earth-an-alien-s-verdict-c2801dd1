#!/usr/bin/env python3
"""One-Star Earth: An Alien's Verdict.

Writes a two-sentence one-star review of planet Earth, filed by a
disappointed alien tourist, to /output/entry.txt.

Pure standard library only.
"""

import os
import re
import tempfile

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 250

# One specific grievance, deadpan: the airport shuttle and the rain.
# The verdict closes the way a real review site would publish it.
REVIEW = (
    "The airport shuttle runs on a timetable the locals describe as "
    "'roughly', so I waited forty minutes in rain that turned out not to "
    "be a delay, but the climate. "
    "One star; the planet charges extra for the privilege of getting wet "
    "while waiting."
)


def count_sentences(text):
    """Count sentences: fragments split on terminal punctuation.

    The review holds exactly two: the grievance, then the verdict.
    """
    parts = [p for p in re.split(r"[.!?]+", text) if p.strip()]
    return len(parts)


def validate(text):
    """Check the review against the sealed gate's rules.

    The gate requires UTF-8 text of 1 to 250 characters, not only
    whitespace, and the bounty caps the review at two sentences.
    """
    if not text or not text.strip():
        raise ValueError("review is empty or only whitespace")
    if text != text.strip():
        raise ValueError("review has leading or trailing whitespace")
    if "\n" in text:
        raise ValueError("review must not contain a newline")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "review is %d characters, outside the 1-%d range"
            % (len(text), MAX_CHARS)
        )
    if count_sentences(text) > 2:
        raise ValueError("review has more than two sentences")
    if "!" in text:
        raise ValueError("review must stay deadpan: no exclamation marks")
    text.encode("utf-8")  # must be valid UTF-8 text
    return text


def main():
    text = validate(REVIEW)
    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    # Atomic write: temp file in the same directory, then replace.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(OUTPUT_PATH, 0o644)
    # Read back and verify byte-for-byte equality and mode.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise ValueError("read-back mismatch: output differs from review")
    mode = os.stat(OUTPUT_PATH).st_mode & 0o777
    if mode != 0o644:
        raise ValueError("output mode is %o, expected 0644" % mode)
    print(
        "Wrote %d characters (%d sentences) to %s:"
        % (len(text), count_sentences(text), OUTPUT_PATH)
    )
    print(text)


if __name__ == "__main__":
    main()
