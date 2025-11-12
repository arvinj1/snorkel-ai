# Root CMakeLists.txt
cmake_minimum_required(VERSION 3.10)
project(PluginSystem CXX)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Add subdirectories
add_subdirectory(src/vendored/mylib)
add_subdirectory(src/plugin)

# Smoke test executable
add_executable(smoke_test smoke_test.cpp)
target_link_libraries(smoke_test PRIVATE dl)
set_target_properties(smoke_test PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}"
)
