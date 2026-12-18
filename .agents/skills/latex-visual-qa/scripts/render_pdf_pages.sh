#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "Usage: $0 <pdf_path> <out_dir> [page_or_range ...]" >&2
  echo "Example: $0 main.pdf /tmp/preview 1 13 20-23" >&2
  exit 1
fi

PDF_PATH="$1"
OUT_DIR="$2"
shift 2

if [[ ! -f "$PDF_PATH" ]]; then
  echo "PDF not found: $PDF_PATH" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
rm -f "$OUT_DIR"/*.png

if [[ $# -eq 0 ]]; then
  pdftoppm -png -r 130 "$PDF_PATH" "$OUT_DIR/page"
else
  for spec in "$@"; do
    if [[ "$spec" =~ ^([0-9]+)-([0-9]+)$ ]]; then
      pdftoppm -png -r 130 -f "${BASH_REMATCH[1]}" -l "${BASH_REMATCH[2]}" "$PDF_PATH" "$OUT_DIR/page"
    elif [[ "$spec" =~ ^[0-9]+$ ]]; then
      pdftoppm -png -r 130 -f "$spec" -l "$spec" "$PDF_PATH" "$OUT_DIR/page"
    else
      echo "Invalid page spec: $spec (expected N or A-B)" >&2
      exit 1
    fi
  done
fi

ls -1 "$OUT_DIR"/*.png
