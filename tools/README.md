# APK inspection and ARM64 porting tools

This repository now includes a reproducible inspection toolchain. It can identify the ABIs packaged in an APK and inspect its native ELF libraries. It does **not** automatically translate 32-bit machine code into 64-bit machine code.

## Included tools

- **Android SDK Build Tools**: `aapt`, `apksigner` for APK metadata/signature inspection.
- **APKTool**: decode Android resources and manifest for inspection.
- **JADX**: inspect/decompile DEX code for learning and compatibility analysis.
- **ADB**: communicate with a device or emulator.
- **LLVM/ELF tools**: inspect native library architecture.
- **CMake + Ninja + Android NDK**: rebuild native code for `arm64-v8a` when the original source and required dependencies are available.
- **Python analyzer**: existing web report and ZIP/ABI checks.

## Run in GitHub Codespaces / Linux

```bash
bash tools/check_toolchain.sh
bash tools/analyze_apk.sh /path/to/your-game.apk
```

The analysis output is written to `apk-report/`. Keep private or proprietary APKs out of public commits and issue attachments.

## Docker tool environment

Build the inspection image:

```bash
docker build -f Dockerfile.tools -t apk-arm64-toolbox .
docker run --rm -it -v "$PWD:/work" -w /work apk-arm64-toolbox bash
bash tools/check_toolchain.sh
bash tools/analyze_apk.sh /work/game.apk /work/apk-report
```

For native rebuilding, install an Android NDK through Android SDK Manager and set `ANDROID_NDK_HOME`. The CMake template in `porting-template/` is a starting point only; it needs the actual game's own source code and dependencies.

## What happens next

- If the APK already contains `lib/arm64-v8a/`, check manifest/device requirements and missing dependencies; it may already have a 64-bit build.
- If it contains only `lib/armeabi-v7a/`, a genuine ARM64 port requires source code and ARM64-compatible libraries from the developer.
- If it contains no native `.so` files, the incompatibility may instead be caused by Android API, target SDK, package, graphics, or other runtime requirements.

Only inspect or modify APKs you own or are authorized to work with. This toolbox does not bypass DRM, anti-cheat, licensing, or server-side checks.
