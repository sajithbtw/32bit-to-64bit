# ARM64 porting toolchain

The repository's tooling is intended to make the diagnosis and legitimate source-based porting workflow concrete.

1. Run `tools/analyze_apk.sh` on the APK.
2. Review `apk-report/native-libraries.txt` and `apk-report/summary.txt`.
3. Obtain the original source project and all native dependencies from the game's developer or your own project.
4. Configure the Android NDK with both required ABIs (for example, `armeabi-v7a` and `arm64-v8a`) in the source build.
5. Rebuild every native dependency for ARM64, then package, sign, and test the resulting APK.

A 32-bit `.so` is compiled machine code. Renaming it, changing the APK manifest, or copying it into an `arm64-v8a` directory cannot make it ARM64. APK-only access generally permits inspection, not a reliable native port. For third-party games, request an official 64-bit release rather than altering protected binaries or game services.
