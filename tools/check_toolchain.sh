#!/usr/bin/env bash
set -u
missing=0
for cmd in java adb aapt apksigner apktool jadx cmake ninja clang llvm-readelf readelf file unzip; do
  if command -v "$cmd" >/dev/null 2>&1; then
    printf 'OK      %-16s %s\n' "$cmd" "$(command -v "$cmd")"
  else
    printf 'MISSING %-16s\n' "$cmd"
    missing=1
  fi
done
if command -v java >/dev/null 2>&1; then java -version 2>&1 | head -n 1; fi
if command -v adb >/dev/null 2>&1; then adb version | head -n 1; fi
if command -v clang >/dev/null 2>&1; then clang --version | head -n 1; fi
exit "$missing"
