#!/usr/bin/env bash
set -Eeuo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 /path/to/game.apk [output-directory]" >&2
  exit 2
fi
APK="$(realpath "$1")"
OUT="${2:-apk-report}"
mkdir -p "$OUT"

if [[ ! -f "$APK" ]]; then echo "APK not found: $APK" >&2; exit 2; fi
for cmd in unzip file readelf; do
  command -v "$cmd" >/dev/null || { echo "Missing tool: $cmd" >&2; exit 3; }
done

echo "APK: $APK" | tee "$OUT/summary.txt"
echo "SHA256: $(sha256sum "$APK" | cut -d' ' -f1)" | tee -a "$OUT/summary.txt"
echo | tee -a "$OUT/summary.txt"
echo "=== Native libraries by ABI ===" | tee -a "$OUT/summary.txt"
unzip -Z1 "$APK" | grep -E '^lib/[^/]+/[^/]+\.so$' | sort | tee "$OUT/native-libraries.txt" || true
echo | tee -a "$OUT/summary.txt"
echo "=== ELF architecture ===" | tee -a "$OUT/summary.txt"
while IFS= read -r entry; do
  [[ -n "$entry" ]] || continue
  echo "--- $entry" | tee -a "$OUT/summary.txt"
  unzip -p "$APK" "$entry" > "$OUT/current-library.so"
  file "$OUT/current-library.so" | tee -a "$OUT/summary.txt"
  readelf -h "$OUT/current-library.so" 2>/dev/null | grep -E 'Class:|Machine:' | tee -a "$OUT/summary.txt" || true
done < "$OUT/native-libraries.txt"
rm -f "$OUT/current-library.so"

echo | tee -a "$OUT/summary.txt"
echo "=== APK metadata ===" | tee -a "$OUT/summary.txt"
if command -v aapt >/dev/null; then aapt dump badging "$APK" > "$OUT/badging.txt" 2>&1 || true; cat "$OUT/badging.txt" | tee -a "$OUT/summary.txt"; else echo "aapt unavailable; install Android SDK build-tools." | tee -a "$OUT/summary.txt"; fi
if command -v apktool >/dev/null; then apktool d -f -s "$APK" -o "$OUT/apktool" >/dev/null 2>&1 && echo "Decoded resources/manifest: $OUT/apktool" | tee -a "$OUT/summary.txt" || echo "apktool decode failed." | tee -a "$OUT/summary.txt"; fi
if command -v jadx >/dev/null; then jadx --no-res -d "$OUT/jadx" "$APK" >/dev/null 2>&1 && echo "DEX decompilation output: $OUT/jadx" | tee -a "$OUT/summary.txt" || echo "jadx could not decompile this APK." | tee -a "$OUT/summary.txt"; fi

echo
echo "Report written to: $OUT"
echo "Note: analysis does not convert 32-bit native code into 64-bit code."
