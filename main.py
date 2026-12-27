#!/usr/bin/env python3
"""Balanced brackets checker.

Reads the single .in file from the input directory and writes one
verdict per line ("true" or "false", LF-terminated) to the matching
.out file in the output directory.

Rules implemented exactly:
- A line ends at an LF (0x0A) and nowhere else. Vertical tab, form
  feed, U+001C-U+001F, U+0085, U+2028, U+2029, NUL, BOM and every
  other character are ordinary line content. Working on raw bytes
  makes this automatic: none of those characters contains byte 0x0A,
  and the six bracket characters are single ASCII bytes that never
  occur inside a multi-byte UTF-8 sequence.
- Only ( ) [ ] { } count, wherever they stand (quotes, backslashes,
  comments and angle brackets mean nothing).
- A line is balanced when every opener is closed by the matching
  kind later on the same line, in reverse order of opening. An
  empty line, or a line with no brackets, is balanced.
- Empty lines are preserved, including a first or last empty line:
  the verdict is emitted at each LF, so a file ending in two LFs
  yields a verdict for the trailing empty line, and no verdict is
  invented after the final LF.

Performance: one bytes.translate pass (C speed) over the whole
file keeps only bracket bytes and LFs, so megabyte lines of prose
cost almost nothing in Python, and iterating the resulting bytes
yields plain ints. The stack is a bytearray, so nests 10,800 deep
(or far deeper) never touch the recursion limit. Output is built
as a list of byte strings and written in a single write.
"""

import os

# Every byte except the six brackets and LF: deleted before judging.
_DELETE = bytes(b for b in range(256) if b not in b"()[]{}\n")

# Opener byte -> the closer byte that must match it.
_CLOSER_FOR = {40: 41, 91: 93, 123: 125}  # ( -> )   [ -> ]   { -> }
_LF = 10


def verdicts(data):
    """Return the output bytes for the whole input file content."""
    out = []
    append = out.append
    stack = bytearray()  # expected closer bytes, innermost last
    closer_for = _CLOSER_FOR
    ok = True
    for byte in data.translate(None, _DELETE):
        if byte == _LF:
            append(b"true\n" if ok and not stack else b"false\n")
            stack.clear()
            ok = True
        elif not ok:
            # Line already unbalanced; only its LF matters now.
            continue
        elif byte in closer_for:
            stack.append(closer_for[byte])
        elif stack and stack[-1] == byte:
            stack.pop()
        else:
            # Closer with nothing open, or kinds crossing.
            ok = False
    if data and not data.endswith(b"\n"):
        # The brief promises a trailing LF, but judge a final
        # unterminated line rather than dropping it.
        out.append(b"true\n" if ok and not stack else b"false\n")
    return b"".join(out)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(
        name for name in os.listdir(input_dir) if name.endswith(".in")
    )
    if not names:
        names = sorted(os.listdir(input_dir))
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(input_dir, name), "rb") as handle:
        data = handle.read()
    result = verdicts(data)
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, stem + ".out")
    with open(out_path, "wb") as handle:
        handle.write(result)
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass


if __name__ == "__main__":
    main()
