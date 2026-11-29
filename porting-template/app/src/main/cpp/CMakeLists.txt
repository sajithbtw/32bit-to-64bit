cmake_minimum_required(VERSION 3.22.1)
project(game_native_port LANGUAGES C CXX)

# Replace these sample names and paths with your actual source files.
# All native dependencies must be rebuilt for the selected Android ABI.
add_library(game_native SHARED
    src/main/cpp/native-lib.cpp
)
target_compile_features(game_native PRIVATE cxx_std_17)
target_compile_options(game_native PRIVATE -Wall -Wextra)
