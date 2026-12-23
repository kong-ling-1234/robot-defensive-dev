"""Offline oracle for a single source of expiring commands. Reads stdin only."""
import argparse
import sys


class Violation(Exception):
    pass


def check(lines, ttl):
    state = "idle"
    last = -1
    current = None
    expires = None
    seen = set()
    sends = 0
    ended = False
    for number, line in enumerate(lines, 1):
        fields = line.split()
        if not fields:
            continue
        where = "line {}".format(number)
        if ended or len(fields) < 2 or not fields[0].isascii() or not fields[0].isdigit():
            raise ValueError(where + " invalid record or data after end")
        now, event = int(fields[0]), fields[1]
        if now < last:
            raise ValueError(where + " time moved backwards")
        last = now
        if event not in ("arm", "cmd", "send", "fault", "clear", "tick", "end"):
            raise ValueError(where + " unknown event")
        if len(fields) != (3 if event in ("cmd", "send") else 2):
            raise ValueError(where + " wrong field count")
        if event == "fault" or (expires is not None and now >= expires):
            state, current, expires = "fault", None, None
        if event == "clear":
            if state != "fault":
                raise ValueError(where + " clear without fault")
            state = "idle"
        elif event == "arm":
            if state != "idle":
                raise Violation(where + " arm from " + state)
            state = "armed"
        elif event == "cmd":
            key = fields[2]
            if key in seen:
                raise Violation(where + " repeated intent ID")
            seen.add(key)
            if state == "armed":
                current, expires = key, now + ttl
        elif event == "send":
            if state != "armed" or current != fields[2]:
                raise Violation("{} forbidden send {} (state={}, latest={})".format(
                    where, fields[2], state, current))
            sends += 1
        elif event == "end":
            ended = True
    if not ended or sends == 0:
        raise ValueError("incomplete trace or no positive control send")
    return sends


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ttl-ms", type=int, required=True)
    args = parser.parse_args()
    if args.ttl_ms <= 0:
        parser.error("ttl-ms must be positive")
    try:
        count = check(sys.stdin, args.ttl_ms)
    except Violation as error:
        print("FAIL", error, file=sys.stderr)
        return 1
    except ValueError as error:
        print("INVALID", error, file=sys.stderr)
        return 2
    print("PASS: {} task sends checked against the trace model".format(count))
    return 0


if __name__ == "__main__":
    sys.exit(main())
