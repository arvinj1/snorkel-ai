# CMake Plugin PIC Linking - Terminal-Bench Task

Fix a CMake-based C++ project where building a shared plugin fails to link due to a vendored static library compiled without -fPIC (Position Independent Code).

## Quick Summary

**Problem**: A plugin that uses a vendored static library fails to link with relocation errors because the static library lacks `-fPIC`.

**Solution**: Modify the CMakeLists.txt to set `POSITION_INDEPENDENT_CODE ON` for the static library, rebuild, and verify the plugin links.

**Skills Tested**: CMake configuration, C++ build systems, linker diagnostics, plugin architecture.

## Project Structure

```
src/
├── vendored/mylib/          # Vendored static library (missing -fPIC)
│   ├── mylib.h
│   ├── mylib.cpp
│   └── CMakeLists.txt       # BROKEN: needs POSITION_INDEPENDENT_CODE
└── plugin/                  # Shared library plugin
    ├── plugin.h
    ├── plugin.cpp
    └── CMakeLists.txt

CMakeLists.txt              # Root configuration
smoke_test.cpp              # dlopen() smoke test
```

## Task Description

### The Problem

You're given a C++ project with:
- **mylib**: A vendored (bundled) static library
- **plugin**: A shared object (.so) that links against mylib
- **smoke_test**: A dlopen() test that loads the plugin

When you try to build, the plugin linking fails with:
```
relocation R_X86_64_PC32 against symbol 'xyz' cannot be used when making a shared object
```

### Why?

The vendored static library (`mylib.a`) was compiled **without -fPIC** (Position Independent Code). When linking a shared object on x86-64, all code must be position-independent. A static library with absolute relocations can't be embedded into a relocatable shared object.

### Your Mission

1. **Investigate** the CMakeLists.txt files to understand the build structure
2. **Identify** which static library lacks -fPIC
3. **Fix** the CMakeLists.txt by setting `POSITION_INDEPENDENT_CODE ON`
4. **Rebuild** the project
5. **Verify** the plugin links successfully and the smoke test passes

### Requirements

- ✅ Modify only CMakeLists.txt files (no .cpp source changes)
- ✅ Use CMake's `POSITION_INDEPENDENT_CODE` property (not raw compiler flags)
- ✅ Plugin must build as a valid ELF shared object
- ✅ Smoke test must run without errors (exit code 0)
- ✅ All source files must remain unchanged

## Building and Testing

### Local Build

```bash
# Create build directory
mkdir build
cd build

# Configure (will likely fail with relocation errors)
cmake -DCMAKE_BUILD_TYPE=Release ..

# Build (first attempt should fail)
cmake --build .
```

You'll see linker errors like:
```
relocation R_X86_64_PC32 against symbol 'add_numbers' in read-only section '.text' 
cannot be used when making a shared object; recompile with -fPIC
```

### Fix the Build

1. Edit `/app/src/vendored/mylib/CMakeLists.txt`
2. Add this line after `add_library(mylib STATIC mylib.cpp)`:
   ```cmake
   set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)
   ```

3. Rebuild:
   ```bash
   cd build
   rm -rf CMakeFiles CMakeCache.txt
   cmake -DCMAKE_BUILD_TYPE=Release ..
   cmake --build .
   ```

### Verify

```bash
# Check that plugin exists and is a shared object
file plugin/plugin.so    # Should say "shared object"

# Run the smoke test
./smoke_test            # Should print SUCCESS and exit 0
```

## Success Criteria

- ✅ `/app/build/plugin/plugin.so` exists as a valid ELF shared object
- ✅ `/app/build/smoke_test` binary exists and is executable
- ✅ Running `./smoke_test` succeeds (exit code 0)
- ✅ CMakeLists.txt contains `POSITION_INDEPENDENT_CODE ON` for mylib
- ✅ No .cpp source files were modified

## Key Concepts

### Position Independent Code (-fPIC)

- **What**: Code that can be relocated in memory at runtime
- **Why shared libraries need it**: dlopen() loads at arbitrary addresses; code must work anywhere
- **Static libraries normally**: Don't need it (linked directly into executables at fixed addresses)
- **Exception**: Static libraries linked into shared objects MUST be PIC

### CMake Properties vs Compiler Flags

Good approach:
```cmake
set_target_properties(mylib PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

Bad approach (don't do this):
```cmake
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -fPIC")
```

Why the good way?
- Cross-platform: Works on Windows/Mac/Linux with appropriate compiler flags
- Proper dependency tracking: CMake knows to rebuild when property changes
- Cleaner: Separates build semantics from compiler-specific flags

## Hints

- Use `file` command to verify plugin.so is a shared object
- Use `readelf -l plugin.so` to inspect ELF headers
- Use `nm -D plugin.so` to list exported symbols
- Use `ldd plugin.so` to check dependencies
- The error message itself points to the solution: "recompile with -fPIC"

## Files You Can Modify

Only modify:
- `/app/src/vendored/mylib/CMakeLists.txt` (add the POSITION_INDEPENDENT_CODE property)
- `/app/src/plugin/CMakeLists.txt` (if needed)
- `/app/CMakeLists.txt` (if needed)

Do NOT modify:
- Any `.cpp` source files
- Any `.h` header files

## Testing

The test suite (not visible during task) validates:
1. Plugin exists and is a valid shared object
2. Smoke test binary exists and runs
3. Source files were not modified
4. CMakeLists.txt contains the PIC fix
5. Plugin actually works (dlopen + function call)

## Related Concepts

- **dlopen()**: Runtime dynamic library loading
- **Relocations**: Address-relative references in code
- **ELF format**: Executable and Linkable Format (Linux standard)
- **Linker**: Links object files and libraries into executables/shared objects
- **CMake**: Build system generator (creates Makefiles, Ninja files, etc.)

## References

- CMake `POSITION_INDEPENDENT_CODE`: https://cmake.org/cmake/help/latest/prop_tgt/POSITION_INDEPENDENT_CODE.html
- Linux dlopen manual: `man dlopen`
- GCC -fPIC documentation: https://gcc.gnu.org/onlinedocs/gcc/Code-Gen-Options.html

---

**Difficulty**: Medium | **Category**: Build Systems | **Estimated Time**: 30-90 minutes
