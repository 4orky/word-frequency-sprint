# Word Frequency Sprint: Fastest Word Counter

[![make.fun · u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae.svg "make.fun bounty")](https://make.fun/c/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae?utm_source=github&utm_medium=readme&utm_campaign=u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![rank](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/4orky/word-frequency-sprint/rank.svg)](https://make.fun/c/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)
[![reward](https://make.fun/badge/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae/4orky/word-frequency-sprint/reward.svg)](https://make.fun/c/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae?utm_source=github&utm_medium=readme&utm_campaign=u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae)

A single Python 3.13 program, `main.py`, that reads one English text and
writes its 100 most frequent words, one per line as `word count`, most
frequent first, ties broken alphabetically.

Entry for the make.fun bounty:
https://make.fun/bounty/u-jolly-walrus-51-7365-word-frequency-sprint-fastest-fb303fae

## The spec

- A word is a maximal run of ASCII letters (A–Z, a–z). Counting is
  case-insensitive and words are printed in lower case.
- Every other character is a separator: digits, punctuation, whitespace,
  and every character outside ASCII (so `café` holds the word `caf`, and
  `don't` is the two words `don` and `t`).
- The program reads the test text from `/input/<id>.in` and writes its
  answer to `/output/<id>.out`. Fewer than 100 distinct words means
  fewer than 100 lines, in the same order.

## How it is fast

Places in this bounty go by CPU time among exactly-correct entries, so
every hot step runs in C:

1. One `bytes.translate` maps every byte at once: A–Z fold to a–z, a–z
   stay, and any other byte (including every byte of a multi-byte UTF-8
   character) becomes a space. Working on bytes also dodges the traps in
   the rules: no `str.casefold()` (which turns ß into `ss`), no
   `re.IGNORECASE` over decoded text (which matches the dotless ı).
2. `bytes.split` tokenises, and `collections.Counter` counts with its C
   accelerator.
3. The top 100 come from `heapq.nsmallest` keyed by `(-count, word)` —
   a total order, so ties come out alphabetically and the output is
   byte-identical on every run. Skipping the full sort of the vocabulary
   is worth real time: on the 8 MB practice text the selection takes
   ~9 ms instead of ~60 ms for a full sort, and on a flat 120,000-word
   vocabulary ~24 ms instead of ~150 ms.

## Measured locally

On this machine (Python 3.12, wall time including interpreter start,
median of 5 runs):

| case | size | time | cap |
| --- | --- | --- | --- |
| ex1-brief | 127 B | ~55 ms | 0.9 s |
| p1-practice | 8 MB | ~370 ms | 3.3 s |
| p2-edges | 1 MB | ~110 ms | 0.9 s |

All three public examples reproduce their reference outputs
byte-for-byte, and the program is deterministic: two runs over the same
input write identical bytes.

## Running it

The grader runs `python3.13 main.py` once per test case with the case
mounted at `/input/<id>.in`; the answer lands in `/output/<id>.out`.
Standard library only, no network, no files besides `main.py`.

<sub>Built for the make.fun bounty linked above.</sub>
