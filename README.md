# 32bit-to-64bit — APK Compat Lab

A browser-based static Android APK inspection tool and ARM64 porting-workflow starter.

## What it does
- Upload an APK (default limit 200 MB).
- Inspect packaged ABI directories: `armeabi-v7a`, `arm64-v8a`, `x86`, `x86_64`.
- Inspect native ELF class and machine type; flag missing ELF headers and ABI-folder mismatches.
- Inventory DEX files, manifest format, likely Unity/Unreal/Godot hints and largest archive entries.
- Produce practical next steps for a genuine ARM64 port.
- Download a starter NDK/CMake ARM64 project from `/porting-kit.zip`.
- JSON API at `POST /api/analyze`; JSON report download at `POST /api/analyze.json`.

## Critical limitation
There is no general-purpose APK-only process that translates arbitrary 32-bit native game code into working 64-bit code. An APK does not contain the original C/C++ source or all build configuration. A genuine port requires the original source (or vendor-provided ARM64 libraries), rebuilding every native dependency for `arm64-v8a`, adapting engine/plugins, then signing and testing the result. This project does not claim to convert/re-sign proprietary games automatically.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## API
```bash
curl -F "apk=@game.apk" http://127.0.0.1:5000/api/analyze
curl -F "apk=@game.apk" -X POST http://127.0.0.1:5000/api/analyze.json -o report.json
```

## Configuration
- `MAX_UPLOAD_MB`: upload limit in MB (default 200).
- Run behind HTTPS and a production WSGI server (the included Procfile uses Gunicorn).
- Set upload limits and rate limiting appropriately before public deployment. Uploaded APKs are analyzed in memory and not intentionally stored.

## Repository structure
- `analyzer.py`: ZIP/APK and ELF static inspection.
- `app.py`: Flask UI and API.
- `templates/`, `static/`: responsive upload/report interface.
- `porting-template/`: starter Android Gradle/NDK/CMake project.
- `tests/`: analyzer tests.
- `.github/workflows/ci.yml`: automated test workflow.

## Security
The analyzer never executes APK code. It rejects malformed archives and applies archive entry, decompressed-size and compression-ratio limits. Do not expose an upload service publicly without HTTPS, rate limiting, resource controls and a clear data-retention policy.
