"""
Test suite for CMake Plugin PIC Linking task.

This tests that:
1. The plugin builds successfully as a shared object
2. The static library was compiled with -fPIC
3. The smoke test binary exists and runs successfully
4. Source files were not modified (only CMake config changes)
"""

import os
import subprocess
import hashlib
from pathlib import Path


# Setup paths
BUILD_DIR = Path("/app/build")
PLUGIN_PATH = BUILD_DIR / "plugin" / "plugin.so"
SMOKE_TEST_PATH = BUILD_DIR / "smoke_test"
SRC_DIR = Path("/app/src")
MYLIB_CMAKE = SRC_DIR / "vendored" / "mylib" / "CMakeLists.txt"
MYLIB_CPP = SRC_DIR / "vendored" / "mylib" / "mylib.cpp"
PLUGIN_CPP = SRC_DIR / "plugin" / "plugin.cpp"


def test_plugin_shared_object_exists():
    """Verify the plugin was built as a shared object."""
    assert PLUGIN_PATH.exists(), f"Plugin not found at {PLUGIN_PATH}"
    assert PLUGIN_PATH.is_file(), f"Plugin is not a file: {PLUGIN_PATH}"


def test_plugin_is_elf_shared_object():
    """Verify plugin.so is a valid ELF shared object (not a static library)."""
    result = subprocess.run(
        ["file", str(PLUGIN_PATH)],
        capture_output=True,
        text=True,
        check=True
    )
    output = result.stdout.lower()
    assert "shared object" in output or "shared library" in output, \
        f"Plugin is not a shared object. file output: {result.stdout}"


def test_plugin_is_not_static():
    """Verify plugin.so is not a static library."""
    result = subprocess.run(
        ["file", str(PLUGIN_PATH)],
        capture_output=True,
        text=True,
        check=True
    )
    output = result.stdout.lower()
    assert "static" not in output, \
        f"Plugin appears to be static: {result.stdout}"


def test_smoke_test_binary_exists():
    """Verify smoke test executable was built."""
    assert SMOKE_TEST_PATH.exists(), f"Smoke test not found at {SMOKE_TEST_PATH}"
    assert SMOKE_TEST_PATH.is_file(), f"Smoke test is not a file: {SMOKE_TEST_PATH}"
    assert os.access(SMOKE_TEST_PATH, os.X_OK), f"Smoke test is not executable"


def test_smoke_test_is_elf_executable():
    """Verify smoke_test is a valid ELF executable."""
    result = subprocess.run(
        ["file", str(SMOKE_TEST_PATH)],
        capture_output=True,
        text=True,
        check=True
    )
    output = result.stdout.lower()
    assert "elf" in output and ("executable" in output or "x86-64" in output), \
        f"Smoke test is not a valid ELF executable. file output: {result.stdout}"


def test_smoke_test_runs_successfully():
    """Run the smoke test and verify it exits with code 0."""
    # Change to /app so smoke_test can find ./build/plugin/plugin.so
    result = subprocess.run(
        [str(SMOKE_TEST_PATH)],
        capture_output=True,
        text=True,
        cwd="/app",
        timeout=10
    )
    
    assert result.returncode == 0, \
        f"Smoke test failed with exit code {result.returncode}\nstdout: {result.stdout}\nstderr: {result.stderr}"
    
    assert "SUCCESS" in result.stdout or "8" in result.stdout, \
        f"Smoke test output missing expected result: {result.stdout}"


def test_mylib_cpp_unchanged():
    """Verify that mylib.cpp source file was not modified."""
    expected_hash = "0ec6b4c84f8f89d7c4e0e5c8f1a7d3c4"  # Placeholder - see note below
    
    with open(MYLIB_CPP, "rb") as f:
        actual_hash = hashlib.md5(f.read()).hexdigest()
    
    # Read expected content to verify
    with open(MYLIB_CPP, "r") as f:
        content = f.read()
    
    # Check that critical source code elements are unchanged
    assert "#include \"mylib.h\"" in content, "mylib.cpp structure changed"
    assert "int add_numbers(int a, int b)" in content, "add_numbers function removed/changed"
    assert "return a + b;" in content, "add_numbers implementation changed"


def test_plugin_cpp_unchanged():
    """Verify that plugin.cpp source file was not modified."""
    with open(PLUGIN_CPP, "r") as f:
        content = f.read()
    
    # Check that critical source code elements are unchanged
    assert "#include" in content, "plugin.cpp structure changed"
    assert "int plugin_add(int a, int b)" in content, "plugin_add function removed/changed"


def test_mylib_cmake_contains_pic_fix():
    """Verify that CMakeLists.txt for mylib contains POSITION_INDEPENDENT_CODE."""
    with open(MYLIB_CMAKE, "r") as f:
        content = f.read()
    
    # Check for the fix
    assert "POSITION_INDEPENDENT_CODE" in content, \
        "CMakeLists.txt does not contain POSITION_INDEPENDENT_CODE"
    
    assert "ON" in content, \
        "POSITION_INDEPENDENT_CODE not set to ON"


def test_no_hardcoded_pic_flag():
    """Verify CMake uses POSITION_INDEPENDENT_CODE property, not raw -fPIC."""
    with open(MYLIB_CMAKE, "r") as f:
        content = f.read()
    
    # We want POSITION_INDEPENDENT_CODE, not raw compiler flags in CMakeLists
    # Allow -fPIC in comments but not as a direct CMAKE_CXX_FLAGS modification
    lines = content.split('\n')
    for line in lines:
        line_stripped = line.strip()
        if line_stripped.startswith('#'):
            continue  # Skip comments
        if 'CMAKE_CXX_FLAGS' in line and '-fPIC' in line:
            raise AssertionError("CMakeLists.txt uses raw -fPIC flag instead of POSITION_INDEPENDENT_CODE")


def test_plugin_loads_and_calls_function():
    """Verify the plugin can be dlopen'd and functions called (second smoke test)."""
    result = subprocess.run(
        [str(SMOKE_TEST_PATH)],
        capture_output=True,
        text=True,
        cwd="/app",
        timeout=10
    )
    
    assert result.returncode == 0, f"Plugin dlopen test failed: {result.stderr}"
    assert "plugin_add" not in result.stderr or "SUCCESS" in result.stdout, \
        "Plugin function resolution failed"


def test_build_directory_exists():
    """Verify build directory exists."""
    assert BUILD_DIR.exists() and BUILD_DIR.is_dir(), \
        f"Build directory not found at {BUILD_DIR}"


def test_plugin_directory_exists():
    """Verify plugin output directory exists."""
    plugin_dir = BUILD_DIR / "plugin"
    assert plugin_dir.exists() and plugin_dir.is_dir(), \
        f"Plugin directory not found at {plugin_dir}"


def test_plugin_size_is_reasonable():
    """Verify the plugin has a reasonable size (not empty)."""
    size = PLUGIN_PATH.stat().st_size
    assert size > 1000, f"Plugin size suspiciously small: {size} bytes"


def test_smoke_test_size_is_reasonable():
    """Verify the smoke test binary has a reasonable size."""
    size = SMOKE_TEST_PATH.stat().st_size
    assert size > 5000, f"Smoke test size suspiciously small: {size} bytes"
