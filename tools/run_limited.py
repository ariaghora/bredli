#!/usr/bin/env python3
"""Run a command under the harness limits of tests/limits.py (time, process-group memory, output; kills the group).

    python3 tools/run_limited.py TIMEOUT_SECONDS MAX_RSS_MIB command [args...]

Exit code: the command's, or 97 when a limit was reached (the label is printed on stderr).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tests'))
import limits  # noqa: E402


def main() -> int:
    timeout, rss_mib, argv = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
    r = limits.run_limited(argv, timeout, cwd=os.getcwd(), max_rss=rss_mib * 1024 * 1024, max_out=64 * 1024 * 1024)
    sys.stdout.buffer.write(r.out)
    sys.stdout.buffer.flush()
    sys.stderr.buffer.write(r.err)
    sys.stderr.flush()
    if r.limit:
        print('LIMIT', r.limit, file=sys.stderr)
        return 97
    return r.rc if r.rc is not None else 1


sys.exit(main())
