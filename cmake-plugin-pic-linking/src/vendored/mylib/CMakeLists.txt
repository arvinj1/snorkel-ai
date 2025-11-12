# Static library without -fPIC (intentionally broken for the task)
cmake_minimum_required(VERSION 3.10)

add_library(mylib STATIC mylib.cpp)

# INTENTIONALLY MISSING: set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)
# This causes the task - the agent must add this line

target_include_directories(mylib PUBLIC ${CMAKE_CURRENT_SOURCE_DIR})
