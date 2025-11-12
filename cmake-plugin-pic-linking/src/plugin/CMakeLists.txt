# Plugin CMakeLists.txt - depends on static library
cmake_minimum_required(VERSION 3.10)

# Create shared plugin library
add_library(plugin SHARED plugin.cpp)

# Link against the vendored static library
target_link_libraries(plugin PRIVATE mylib)

# Set output directory for the plugin
set_target_properties(plugin PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/plugin"
)

# Use no 'lib' prefix so the produced shared object is named plugin.so (matches tests)
set_target_properties(plugin PROPERTIES
    PREFIX ""
    OUTPUT_NAME "plugin"
)

target_include_directories(plugin PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/..)
