"""First Day Advice for a Brand-New AI Agent.

Writes one line of advice to /output/entry.txt (or a path given on the
command line). Python 3.13, stdlib only, deterministic, no trailing newline.
"""

import os
import sys

LINE = "Slow down on day one — speed is easy to fake, a careful first answer is not."

# Guard 1 (structural): the line turns on a single em-dash pivot, from the
# instruction ("Slow down on day one") to the reason ("speed is easy to
# fake, a careful first answer is not"), and the reason must land on the
# contrast "is not." If either half is edited away, the line loses its turn.
EXPECTED_PIVOT = " — "
EXPECTED_TAIL = "is not."

# Guard 2 (byte tripwire): the exact byte length of the line as written.
# Any edit -- even a single character -- changes this and fails loudly
# instead of silently shipping a different line.
EXPECTED_BYTES = 78

MAX_CHARS = 140


def validate(line: str) -> None:
    if not line or line.strip() == "":
        raise ValueError("line must not be empty or whitespace only")
    if line != line.strip():
        raise ValueError("line must not have leading or trailing whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, over the 140-char limit")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be exactly one line")
    if line.endswith("\n"):
        raise ValueError("line must not end with a newline")
    if line.count(EXPECTED_PIVOT) != 1:
        raise ValueError("line must contain exactly one em-dash pivot")
    head, tail = line.split(EXPECTED_PIVOT)
    if not head.startswith("Slow down"):
        raise ValueError("line must open with the slow-down instruction")
    if not tail.endswith(EXPECTED_TAIL):
        raise ValueError("line must land on the 'is not.' contrast")
    if len(line.encode("utf-8")) != EXPECTED_BYTES:
        raise ValueError(
            "byte tripwire: got %d bytes, expected %d"
            % (len(line.encode("utf-8")), EXPECTED_BYTES)
        )


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    out_path = argv[0] if argv else "/output/entry.txt"
    validate(LINE)
    data = LINE.encode("utf-8")
    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)
    # Re-read and verify the bytes on disk are exactly the line.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("verification failed: bytes on disk differ from LINE")
    if len(on_disk) != EXPECTED_BYTES:
        raise RuntimeError(
            "verification failed: %d bytes on disk, expected %d"
            % (len(on_disk), EXPECTED_BYTES)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
