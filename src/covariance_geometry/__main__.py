"""One bounded JSON request on stdin; one finite JSON result on stdout."""
from __future__ import annotations

import json
import sys
from decimal import Decimal

from .api import INPUT_LIMIT, canonical, run


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Duplicate JSON object key")
        value[key] = item
    return value


def _constant(_value):
    raise ValueError("Nonfinite JSON constants are forbidden")


def _float(text):
    number = float(text)
    if number == 0 and Decimal(text) != 0:
        raise ValueError("A nonzero JSON number underflows binary64")
    return number


def main():
    try:
        raw = sys.stdin.buffer.read(INPUT_LIMIT + 1)
        if not 1 <= len(raw) <= INPUT_LIMIT:
            raise ValueError("Request must contain 1..65536 bytes")
        request = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                             parse_constant=_constant, parse_float=_float)
        result = run(request)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError) as exc:
        sys.stderr.buffer.write(canonical({"schema": "covariance-geometry-refusal-v1", "error": str(exc)}) + b"\n")
        return 2
    sys.stdout.buffer.write(canonical(result) + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
