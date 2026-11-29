# ARM64 Porting Starter Kit

This is a source-project starter, not a converter for an already compiled APK.

## Requirements
- Original game/application source code and permission to modify it.
- Android Studio/Gradle and Android NDK.
- ARM64-compatible source for every native dependency.

## Steps
1. Copy the original source into this project or integrate the CMake file into its existing Android module.
2. Set Android ABI filters to arm64-v8a for an ARM64-only test build, or include both armeabi-v7a and arm64-v8a if you intentionally support both.
3. Rebuild each native dependency for arm64-v8a. Do not copy 32-bit .so files into the arm64-v8a folder.
4. Resolve compiler/linker errors and replace unsupported libraries with source-compatible ARM64 versions.
5. Build, sign with your authorized signing key, and test on target devices.

## Important
Changing AndroidManifest.xml, renaming .so files, or changing APK ZIP paths does not translate machine code. A game vendor's proprietary source or libraries cannot be recreated from an APK by this template.
