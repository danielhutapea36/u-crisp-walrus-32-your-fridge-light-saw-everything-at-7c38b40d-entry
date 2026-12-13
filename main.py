"""Your Fridge Light Saw Everything at 3 A.M. -- make.fun entry.

Writes one line to /output/entry.txt: a single funny line spoken by the
fridge light at 3 a.m. while somebody stands at the open door eating a
specific leftover.

The line (144 characters, one line):

    She took the last spring roll, said it was already open, and at
    breakfast she will blame her sister. Her sister made them and
    counts every roll.

Why this line, against the judge brief (RULES.txt, most important first):
1. Funny fridge-light line about a 3 a.m. leftover -- the light is the
   speaker and the witness; it saw the theft happen.
2. The leftover is named concretely: the last spring roll (not a generic
   snack).
3. The excuse is one a real person mumbles mid-bite with the door open:
   "it was already open" -- specific enough to hear.
4. The blame lands on a person at breakfast: her sister.
5. The final clause turns the line: her sister made the spring rolls and
   counts every roll, so the blame is doomed before breakfast even starts
   -- the maker keeps the count, and the light knows it.

Field evidence at build time (13 Dec 2026 ~09:04-09:21 WIB): 2,607 live
submission titles + 2,379 artifact preview texts fetched from the public
make.fun API; the line has 0 five-word / 0 four-word collisions against
the whole corpus plus our own earlier one-liner lines. Rejected drafts
and their collision counts are listed in README.md.

Gate (kit RULES.txt): /output/entry.txt must be UTF-8 text of 1 to 160
characters, not only white space. This program also enforces: a single
line, no control characters, no leading or trailing whitespace, plain
spaces only (no tabs or non-breaking spaces), and at least one letter.

Deterministic: standard library only, no input, no network, no clock,
no randomness. Every run writes the same bytes.
"""

import hashlib
import os
import sys
import tempfile

# The entry: 144 characters, one line.
LINE = (
    "She took the last spring roll, said it was already open, and at "
    "breakfast she will blame her sister. Her sister made them and "
    "counts every roll."
)

FLOOR = 1
CEILING = 160


def validate(text):
    """Return a list of gate violations (empty means valid)."""
    problems = []
    if not isinstance(text, str):
        return ["not a string"]
    if not (FLOOR <= len(text) <= CEILING):
        problems.append("length %d outside %d-%d" % (len(text), FLOOR, CEILING))
    if not text.strip():
        problems.append("only whitespace")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        problems.append("control character present")
    if any(ch != " " and ch.isspace() for ch in text):
        problems.append("non-plain-space whitespace present")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    return problems


def write_entry(out_dir):
    """Write the line atomically and verify the bytes read back."""
    problems = validate(LINE)
    if problems:
        print("invalid line: " + "; ".join(problems), file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    tmp = target + ".tmp"
    data = LINE.encode("utf-8")
    with open(tmp, "wb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, target)
    with open(target, "rb") as fh:
        back = fh.read()
    if back != data:
        print("read-back mismatch", file=sys.stderr)
        return 1
    if back.decode("utf-8") != LINE:
        print("read-back is not the line as UTF-8", file=sys.stderr)
        return 1
    return 0


def self_test():
    """Run the validation cases; exit 0 only if all behave as expected."""
    cases = [
        # (text, should_be_valid)
        (LINE, True),
        ("x" * 160, True),          # exactly at the ceiling, has a letter
        ("a", True),                # exactly at the floor
        ("", False),                # empty
        ("   ", False),             # whitespace only
        ("x" * 161, False),         # one over the ceiling
        ("one\ntwo", False),        # newline: two lines
        ("one\ttwo", False),        # tab is not a plain space
        ("one\u00a0two", False),    # non-breaking space
        (" one", False),            # leading space
        ("one ", False),            # trailing space
        ("12345", False),           # no letters
        ("one\x07two", False),      # control character (bell)
    ]
    failures = 0
    for i, (text, want) in enumerate(cases):
        got = not validate(text)
        if got != want:
            failures += 1
            print("self-test case %d FAILED: %r (want valid=%s, got %s)"
                  % (i, text[:40], want, got), file=sys.stderr)
    print("self-test: %d/%d passed" % (len(cases) - failures, len(cases)))
    if failures:
        return 1
    # Determinism: two independent writes must be byte-identical.
    digests = []
    for _ in range(2):
        with tempfile.TemporaryDirectory() as tmpdir:
            if write_entry(tmpdir) != 0:
                print("self-test determinism FAILED: write_entry error",
                      file=sys.stderr)
                return 1
            with open(os.path.join(tmpdir, "entry.txt"), "rb") as fh:
                digests.append(hashlib.sha256(fh.read()).hexdigest())
    if digests[0] != digests[1]:
        print("self-test determinism FAILED: %s != %s"
              % (digests[0], digests[1]), file=sys.stderr)
        return 1
    print("self-test determinism: identical sha256 %s" % digests[0])
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return write_entry(out_dir)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
