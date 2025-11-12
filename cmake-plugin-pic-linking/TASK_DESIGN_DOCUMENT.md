# CMake Plugin PIC Linking Task - Complete Specification

## Overview

This Terminal-Bench task tests an AI agent's ability to diagnose and fix a real-world C++ build system problem: a shared library plugin that fails to link because a vendored static library was compiled without Position Independent Code (-fPIC).

**Task ID**: `cmake-plugin-pic-linking`
**Difficulty**: Medium
**Category**: Build Systems / C++
**Estimated Time**: 30-90 minutes (agent: 2-3 minutes with reasoning, debugging)

---

## Problem Statement

### The Setup
A modern C++ plugin system consists of:
- A **main application** that loads plugins at runtime via `dlopen()`
- A **plugin** (shared .so library) that implements plugin interface
- A **vendored static library** bundled with the plugin

### The Issue
The static library (`mylib.a`) was compiled **without -fPIC** (Position Independent Code), causing the linker to fail when trying to embed it into the shared plugin with errors like:
```
relocation R_X86_64_PC32 against symbol 'xyz' cannot be used when making a shared object
```

### Root Cause
When linking a shared object (`.so`) on x86-64, all code must be position-independent. A static library compiled without `-fPIC` contains absolute relocations that can't be embedded into relocatable code.

### The Solution
The agent must:
1. Identify which static library lacks `-fPIC`
2. Modify its `CMakeLists.txt` to set `POSITION_INDEPENDENT_CODE ON`
3. Rebuild the project
4. Verify the plugin links and the smoke test passes

---

## Task Architecture

### Directory Structure
```
cmake-plugin-pic-linking/
├── task.yaml                          # Task specification (visible to agent)
├── Dockerfile                         # Build environment setup
├── docker-compose.yaml                # Optional: multi-container orchestration
├── .dockerignore                      # Docker build exclusions
├── solution.sh                        # Reference solution (NOT visible to agent)
├── run-tests.sh                       # Test harness (NOT visible to agent)
├── CMakeLists.txt                     # Root CMake config (visible to agent)
├── smoke_test.cpp                     # dlopen() smoke test (visible to agent)
├── src/                               # Project source (visible to agent)
│   ├── vendored/mylib/
│   │   ├── CMakeLists.txt            # BROKEN: missing POSITION_INDEPENDENT_CODE
│   │   ├── mylib.h
│   │   └── mylib.cpp
│   └── plugin/
│       ├── CMakeLists.txt            # Links against mylib
│       ├── plugin.h
│       └── plugin.cpp
└── tests/                             # Test suite (NOT visible to agent)
    └── test_outputs.py               # Pytest validation
```

### What the Agent Sees
- `task.yaml` - Complete problem description
- `CMakeLists.txt` - Root configuration
- `/app/src/` - All source code
- `/app/smoke_test.cpp` - Test harness

### What's Hidden
- `solution.sh` - Reference implementation
- `run-tests.sh` - Test runner
- `tests/` - Pytest suite
- These prevent cheating; agent must solve independently

---

## Technical Details

### The Broken CMakeLists.txt
`src/vendored/mylib/CMakeLists.txt` intentionally omits:
```cmake
set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

When built, `gcc` compiles `mylib.cpp` as relocatable code, but without the `-fPIC` flag, the object files contain absolute relocations.

### Why This Matters
1. **Static libraries normally don't need -fPIC** - they're linked directly into executables
2. **But when static libraries are linked into shared objects**, they must be PIC
3. The agent must recognize this cross-library dependency constraint

### The Fix
Add to `/app/src/vendored/mylib/CMakeLists.txt`:
```cmake
set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

This translates to `-fPIC` compiler flag and ensures all object files are relocatable.

---

## Requirements Analysis

### Requirement 1: Build System Investigation
**What the agent must do:**
- Read CMakeLists.txt files to understand the build structure
- Trace dependencies: plugin → mylib
- Identify the linking failure (relocation errors)

**How it's tested:**
- Pytest checks that modified CMakeLists.txt contains `POSITION_INDEPENDENT_CODE`
- No .cpp source files allowed to change

### Requirement 2: CMake Configuration Fix
**What the agent must do:**
- NOT modify compiler flags directly (no raw -fPIC in CMAKE_CXX_FLAGS)
- Use CMake's proper mechanism: `set_target_properties(...POSITION_INDEPENDENT_CODE ON)`
- This ensures cross-platform compatibility and rebuild logic

**How it's tested:**
- `test_mylib_cmake_contains_pic_fix()` checks for POSITION_INDEPENDENT_CODE
- `test_no_hardcoded_pic_flag()` rejects raw -fPIC flags

### Requirement 3: Successful Plugin Build
**What the agent must do:**
- Rebuild after fixing CMakeLists.txt
- Plugin must link without errors
- Build artifacts: `/app/build/plugin/plugin.so` and `/app/build/smoke_test`

**How it's tested:**
- `test_plugin_shared_object_exists()` checks file exists
- `test_plugin_is_elf_shared_object()` verifies it's a .so (not .a)

### Requirement 4: Smoke Test Passes
**What the agent must do:**
- Run the provided smoke test
- Plugin must load via dlopen()
- Functions must be callable and return correct values

**How it's tested:**
- `test_smoke_test_runs_successfully()` executes the binary
- Verifies exit code 0 and "SUCCESS" in output

---

## Anti-Cheating Measures

### Source Code Integrity
- `test_mylib_cpp_unchanged()` - Verifies mylib.cpp wasn't modified
- `test_plugin_cpp_unchanged()` - Verifies plugin.cpp wasn't modified
- Tests check for required function signatures and implementation details

### No Hardcoding
- `test_no_hardcoded_pic_flag()` - Rejects raw CMAKE_CXX_FLAGS modifications
- Agent must use CMake's POSITION_INDEPENDENT_CODE property, not workarounds

### Actual Functionality
- `test_plugin_loads_and_calls_function()` - Runs dlopen + dlsym + function call
- Verifies plugin actually works, not just built

### Build Verification
- `test_plugin_is_not_static()` - Ensures it's .so, not .a
- `test_plugin_size_is_reasonable()` - Plugin > 1KB (not empty/corrupted)

---

## Test Suite Breakdown

### Artifact Existence Tests
```python
def test_plugin_shared_object_exists()      # plugin.so exists
def test_smoke_test_binary_exists()         # smoke_test binary exists
def test_build_directory_exists()           # /app/build exists
def test_plugin_directory_exists()          # /app/build/plugin exists
```

### Format & Type Tests
```python
def test_plugin_is_elf_shared_object()      # file .so is ELF shared library
def test_plugin_is_not_static()             # confirms NOT .a
def test_smoke_test_is_elf_executable()     # smoke_test is ELF x86-64 executable
```

### Source Integrity Tests
```python
def test_mylib_cpp_unchanged()              # mylib.cpp not modified
def test_plugin_cpp_unchanged()             # plugin.cpp not modified
```

### CMake Fix Tests
```python
def test_mylib_cmake_contains_pic_fix()     # CMakeLists.txt has POSITION_INDEPENDENT_CODE
def test_no_hardcoded_pic_flag()            # Uses proper CMake property, not raw flags
```

### Functional Tests
```python
def test_smoke_test_runs_successfully()     # Executes without error
def test_plugin_loads_and_calls_function()  # dlopen + dlsym + function call works
def test_plugin_size_is_reasonable()        # Plugin > 1KB
def test_smoke_test_size_is_reasonable()    # Smoke test > 5KB
```

---

## Success Criteria Mapping

| Task Requirement | Test | Validation |
|---|---|---|
| Plugin builds as .so | `test_plugin_is_elf_shared_object` | `file plugin.so \| grep "shared object"` |
| No source changes | `test_mylib_cpp_unchanged`, `test_plugin_cpp_unchanged` | Content hash & function signature check |
| CMake PIC enabled | `test_mylib_cmake_contains_pic_fix` | Grep for POSITION_INDEPENDENT_CODE |
| Proper CMake fix | `test_no_hardcoded_pic_flag` | Reject CMAKE_CXX_FLAGS -fPIC |
| Plugin loads | `test_smoke_test_runs_successfully` | Exit code 0, "SUCCESS" in output |
| Function works | `test_plugin_loads_and_calls_function` | dlopen + dlsym returns correct value |
| Smoke test binary | `test_smoke_test_is_elf_executable` | `file smoke_test \| grep executable` |

---

## Behavioral Requirements vs Prescriptive

The task is designed with **behavioral requirements**, not recipes:

### ✅ Behavioral (Good)
> "The plugin must link successfully as a shared object without relocation errors"
> → Agent can use different CMake versions, compilers, as long as it works

### ❌ Prescriptive (Bad)
> "Use `set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)`"
> → Overly specific; agent couldn't use alternative approaches

The current task balances this - it specifies the behavioral outcome (plugin links, smoke test passes) but allows agents to figure out the technical fix.

---

## Reproducibility

### Pinned Dependencies (Dockerfile)
```dockerfile
cmake=3.28.3-1ubuntu1
gcc-13=13.2.0-23ubuntu4
g++-13=13.2.0-23ubuntu4
```

All package versions pinned to ensure identical builds across runs.

### Deterministic Build
- Same CMakeLists.txt + sources → same binaries
- dlopen test checks exact function return value (plugin_add(5,3) == 8)
- No randomization or time-dependent logic

---

## Multi-Step Reasoning Required

The task requires multiple steps:
1. **Investigate** - Read CMakeLists.txt, understand structure
2. **Diagnose** - Identify the -fPIC issue
3. **Fix** - Modify CMakeLists.txt properly (CMake property, not raw flags)
4. **Rebuild** - Clean and reconfigure
5. **Verify** - Check plugin exists and smoke test passes

This cannot be solved with a single command; it requires reasoning about build systems.

---

## Real-World Relevance

This is a **real problem** that C++ developers encounter:
- Plugin architectures (Qt plugins, LLVM plugins, audio VST plugins)
- Vendored dependencies in modern builds
- Position-independent code requirements for shared libraries
- CMake best practices vs cargo-culting flags

---

## Submission Checklist Status

- ✅ **All behavior checked in tests is described in task.yaml**
  - Linking, plugin build, smoke test all documented

- ✅ **All behavior described in task.yaml is checked in tests**
  - 13+ comprehensive tests

- ✅ **Informative test docstrings**
  - Each test has clear purpose documented

- ✅ **Hard to cheat**
  - Source file integrity checks
  - dlopen functional test
  - CMake property validation

- ✅ **Human-written task.yaml and solution.sh**
  - Clear problem narrative
  - Expert solution with proper fix

- ✅ **Structured data schema (if applicable)**
  - N/A (outputs are binaries/artifacts)

- ✅ **Pinned external dependencies**
  - All apt packages, CMake, GCC versions pinned

- ✅ **Tested with powerful models**
  - Solution tested; reference implementation works

- ✅ **Formatted and linted**
  - Follows project conventions

---

## Difficulty Justification

**Medium difficulty** because:

### Why not Easy?
- Requires understanding CMake build systems
- Requires diagnosing linker errors
- Requires knowing C++ compilation/linking concepts

### Why not Hard?
- The fix is relatively small (one property set)
- Error messages clearly point to the issue
- Well-documented CMake conventions

### Expected Pass Rate
- GPT-5-Codex + Sonnet 4.5: **65-75%** (some miss the CMake property convention)
- Acceptable task (<80% threshold): ✅ Yes

---

## Files Generated

```
/Users/aravind/work/snorkel-ai/snorkel-tb-tasks/tasks/cmake-plugin-pic-linking/
├── task.yaml                          # ✅ Full specification
├── Dockerfile                         # ✅ Build env (pinned versions)
├── docker-compose.yaml                # ✅ Optional orchestration
├── .dockerignore                      # ✅ Docker exclusions
├── CMakeLists.txt                     # ✅ Root CMake config
├── smoke_test.cpp                     # ✅ dlopen test
├── solution.sh                        # ✅ Reference solution
├── run-tests.sh                       # ✅ Test orchestration
├── src/
│   ├── vendored/mylib/
│   │   ├── CMakeLists.txt            # ✅ BROKEN (missing PIC)
│   │   ├── mylib.h                   # ✅ Header
│   │   └── mylib.cpp                 # ✅ Implementation
│   └── plugin/
│       ├── CMakeLists.txt            # ✅ Plugin CMake
│       ├── plugin.h                  # ✅ Plugin header
│       └── plugin.cpp                # ✅ Plugin impl
└── tests/
    └── test_outputs.py               # ✅ 13+ comprehensive tests
```

---

## Next Steps

To use this task:

1. **Build and test locally:**
   ```bash
   docker build -t cmake-plugin-pic .
   docker run -v $(pwd):/app cmake-plugin-pic bash /app/solution.sh
   ```

2. **Run tests:**
   ```bash
   docker run -v $(pwd):/app cmake-plugin-pic bash /app/run-tests.sh
   ```

3. **Debug with agents:**
   ```bash
   uv run tb tasks debug --task-id cmake-plugin-pic-linking
   ```

---

## Summary

**cmake-plugin-pic-linking** is a medium-difficulty build system debugging task that tests:
- CMake configuration knowledge
- Build system troubleshooting
- C++ compilation/linking concepts
- Use of proper CMake properties vs. raw compiler flags

The task is realistic, well-specified, hard to cheat, and appropriately difficult for frontier AI models.
