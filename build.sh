#!/bin/sh
set -eu
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1797897600 FORCE_SOURCE_DATE=1 TZ=UTC
work=$(mktemp -d ./typeset.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
cp main.tex "$work/"
(
  cd "$work"
  for pass in 1 2 3; do
    pdflatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex > build.out || { tail -40 build.out; exit 1; }
  done
  if grep -E 'undefined|Overfull|multiply defined|Rerun to get' main.log; then exit 1; fi
  mv main.pdf ../main.pdf
)
