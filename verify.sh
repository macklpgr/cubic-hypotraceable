#!/bin/sh
# Sequential, offline. Run from any directory.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 LEAN_NUM_THREADS=1
unset PYTHONOPTIMIZE
case ${1:---full} in
  --lean) ;;
  --quick|--full|--python)
    python3 --version
    for script in local seeds inverse interfaces tests; do python3 -B "checks/$script.py"; done
    python3 -B checks/verify.py checks/480-8.xz 8
    python3 -B checks/verify.py checks/1100-8.xz 8 bipartite
    python3 -B checks/verify.py checks/1958-11.xz 11
    python3 -B checks/verify.py checks/4460-12.xz 12 bipartite
    python3 -B checks/delete.py 480 28 --summary
    if [ "${1:-}" = --quick ]; then exit 0; fi
    for script in separate exchange_check mixed build grow; do python3 -B "checks/$script.py"; done
    python3 -B supplement/seeds21.py
    python3 -B supplement/check.py
    python3 -B supplement/replay.py
    python3 -B supplement/replay.py 12 684
    if [ "${1:-}" = --python ]; then exit 0; fi
    ;;
  *) echo 'Usage: sh verify.sh [--quick|--python|--lean|--full]' >&2; exit 2 ;;
esac
lean --version
lean -j1 lean/Wing.lean
lean -j1 lean/Transfer.lean
