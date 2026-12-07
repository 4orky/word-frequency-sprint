"""Word Frequency Sprint: fastest word counter.

Reads the single test text from /input/<id>.in and writes the 100 most
frequent words, one per line as ``word count``, to /output/<id>.out.

The harness hands the entry its directories as mounts: in the grading
container they are /input and /output, and the same paths are also set
in the environment as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR, which is
how the entry finds them when graded locally without a container.

A word is a maximal run of ASCII letters (A-Z, a-z).  Counting is
case-insensitive and words are printed in lower case.  Every other byte
(digits, punctuation, whitespace, non-ASCII bytes) is a separator.  Ties
are broken alphabetically, most frequent first.

Speed notes (the whole game here is CPU time on up to 8 MB of text):
everything hot runs in C.  One bytes.translate maps every byte at once
(A-Z folded to a-z, any non-letter to a space), bytes.split tokenises,
collections.Counter counts with its C accelerator, and the top 100 are
picked with heapq.nsmallest keyed by (-count, word), which is a total
order, so ties come out alphabetically and the result is deterministic.
"""

import heapq
import os
from collections import Counter

# Byte -> byte translation table, built once at import.
#   A-Z (65-90)  -> a-z (fold case)
#   a-z (97-122) -> themselves
#   anything else (digits, punctuation, whitespace, every byte >= 128,
#   so every byte of a multi-byte UTF-8 character) -> space (separator)
_TABLE = bytes(
    b + 32 if 65 <= b <= 90 else b if 97 <= b <= 122 else 32
    for b in range(256)
)

_INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
_OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(_INPUT_DIR)
    # The harness mounts exactly one case file, named <id>.in.
    name = next((n for n in names if n.endswith(".in")), names[0])
    with open(os.path.join(_INPUT_DIR, name), "rb") as f:
        data = f.read()

    counts = Counter(data.translate(_TABLE).split())

    # heapq.nsmallest with key (-count, word) is a total order (words are
    # unique), so the result is deterministic and ties come out
    # alphabetically.  It is also far cheaper than sorting the whole
    # vocabulary: on the 8 MB practice text it takes ~9 ms where a full
    # sort takes ~60 ms, and on a flat 120k-word vocabulary ~24 ms
    # where a full sort takes ~150 ms.
    top = heapq.nsmallest(100, counts.items(), key=lambda kv: (-kv[1], kv[0]))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    lines = [w + b" " + str(c).encode("ascii") for w, c in top]
    with open(os.path.join(_OUTPUT_DIR, out_name), "wb") as f:
        if lines:
            f.write(b"\n".join(lines))
            f.write(b"\n")


if __name__ == "__main__":
    main()
